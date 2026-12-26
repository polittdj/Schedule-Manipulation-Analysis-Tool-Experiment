"""LODESTAR 2.8, item 11: the analyst chooses a swimlane's colour, and the record carries it.

The operator's request of 2026-12-18 (item 11: "the user can change swimlane colours") and the
lead's plan A190 (decisions for item 11, premises P5-P7 and P11):

* **Ten named colours** — Blue, Orange, Green, Purple, Gold, Teal, Rose, Olive, Steel, Brown — in
  the exporters' ``LANE_PALETTE`` order (typed here, never read off the module under test).
* **One setting for both pages, keyed by the swimlane's NAME** (P7: a colour keyed by place jumps
  when the list is re-ordered or re-mapped). A lane with no choice keeps its first-seen place's
  colour, so a session with no choice draws what it always drew.
* **The layout carries it** in the lane's ``color`` and its legend chip's — no new layout field
  (P11: a ``Lane`` field moves every studio-state pin) — so every painter reads it unchanged.
* **The record**: format 6 (``base`` = the lists' own format, ``colours``) written ONLY when a
  chosen colour applies to a swimlane of the exported page; else the base format byte for byte.
  All three carriers and the deck's alt text carry it; the released LODESTAR 2.7.0 refuses it by
  name (derived from the released archive, below).
* **Undo and redo** cover it; every refusal changes nothing and says "Nothing changed."
"""

from __future__ import annotations

import datetime as dt
import io
import re
import zipfile

import pytest

from schedule_forensics.lodestar import server as server_mod
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager import Deck
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web.onepager import TEMPLATE_ROWS, onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

TODAY = dt.date(2026, 12, 20)
GEN = "LODESTAR"
MAX = 20 << 20
#: The ten colour names in the exporters' palette order (the operator's decision, typed here).
NAMES = ("Blue", "Orange", "Green", "Purple", "Gold", "Teal", "Rose", "Olive", "Steel", "Brown")
#: The example list's swimlanes, first-seen (the template's rows, typed here).
LANES = ("Flight Manifests", "Dallas", "Crew Life")


def act(st: LodestarState, verb: str, page: str = "timeline", /, **params: str) -> la.Outcome:
    return la.perform(st, st.history, verb, {"page": page, **params}, max_bytes=MAX)


def example(page: str = "timeline") -> LodestarState:
    st = LodestarState()
    act(st, "example", page)
    return st


def drawn(deck: Deck | None) -> dict[str, int]:
    """Every swimlane the deck draws, by name, with its colour — and each legend chip agrees."""
    assert deck is not None
    lanes = {ln.name: ln.color for page in deck.pages for ln in page.lanes}
    chips = {e.label: e.color for page in deck.pages for e in page.legend if e.kind == "lane"}
    assert all(chips[name] == colour for name, colour in lanes.items() if name in chips)
    return lanes


def timeline(st: LodestarState) -> dict[str, int]:
    return drawn(onepager_deck(st, TODAY))


def compare(st: LodestarState) -> dict[str, int]:
    return drawn(onepager_compare_deck(st, TODAY))


def _exports(st: LodestarState) -> dict[str, bytes]:
    pptx = oa.onepager_pptx(st, TODAY, "CUI", GEN, TODAY)
    pdf = oa.onepager_pdf(st, TODAY, "CUI", GEN, TODAY)
    wb = oa.onepager_workbook(st, TODAY, TODAY, GEN)
    assert not isinstance(pptx, str) and not isinstance(pdf, str) and not isinstance(wb, str)
    return {"pptx": pptx.content, "pdf": pdf.content, "xlsx": render_xlsx(wb)}


def _restore(
    data: bytes, kind: str, st: LodestarState | None = None
) -> tuple[LodestarState, la.Outcome]:
    st = st or LodestarState()
    got = la.perform(
        st,
        st.history,
        "upload",
        {"page": "timeline", "kind": "restore"},
        max_bytes=MAX,
        upload=(f"export.{kind}", data),
    )
    return st, got


def _without_record(deck: bytes) -> bytes:
    """The deck as a program that drops the custom XML part re-saves it."""
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(deck)) as src, zipfile.ZipFile(out, "w") as dst:
        for info in src.infolist():
            blob = src.read(info.filename)
            if info.filename.startswith("customXml/"):
                continue
            if info.filename == "[Content_Types].xml":
                blob = re.sub(rb'<Override PartName="/customXml/[^>]*/>', b"", blob)
            if info.filename.endswith(".rels"):
                blob = re.sub(rb"<Relationship [^>]*customXml[^>]*/>", b"", blob)
            dst.writestr(info.filename, blob, zipfile.ZIP_DEFLATED)
    return out.getvalue()


# ── choosing a colour ─────────────────────────────────────────────────────────────────────────


def test_a_chosen_colour_overrides_the_lane_and_its_chip_and_the_rest_keep_their_place() -> None:
    """The example list draws its three swimlanes in colours 0, 1, 2 (their places). Rose chosen
    for Dallas: Dallas and its legend chip are colour 6; the other two keep 0 and 2. One step of
    the log, labelled without any swimlane's name (LAW 1: the log names the action)."""
    st = example()
    assert timeline(st) == dict(zip(LANES, (0, 1, 2), strict=True))
    got = act(st, "colours", lane1="Dallas", colour1="Rose")
    assert got.label == "Bar and milestone colours changed"
    assert st.onepager_lane_colours == (("dallas", 6),)
    assert timeline(st) == {"Flight Manifests": 0, "Dallas": 6, "Crew Life": 2}
    assert st.history.labels()[0] == "Bar and milestone colours changed"


def test_a_choice_follows_its_swimlane_by_name_onto_a_reordered_list_and_the_other_page() -> None:
    """P7 (MUTANT "colour keyed by index"): Teal chosen for Crew Life, the THIRD swimlane. A list
    with Crew Life's rows FIRST is loaded on the Timeline: Crew Life is now first and still Teal,
    and the swimlane now third (Dallas) has its place's colour, 2. On Compare — the example pair,
    the same swimlanes — Crew Life is Teal too: one setting, matched by name (spacing and case
    ignored: "crew  LIFE" names it)."""
    st = example()
    act(st, "colours", lane1="crew  LIFE", colour1="Teal")
    first = tuple(r for r in TEMPLATE_ROWS if r[0] == "Crew Life")
    rest = tuple(r for r in TEMPLATE_ROWS if r[0] != "Crew Life")
    oa.load_list(st, "reordered.xlsx", la._workbook(first + rest), max_bytes=MAX)
    got = timeline(st)
    assert list(got) == ["Crew Life", "Flight Manifests", "Dallas"]
    assert got == {"Crew Life": 5, "Flight Manifests": 1, "Dallas": 2}
    act(st, "example", "compare")
    assert compare(st)["Crew Life"] == 5


def test_default_restores_every_place_colour_and_an_empty_choice_removes_one() -> None:
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose", lane2="Crew Life", colour2="Olive")
    assert timeline(st) == {"Flight Manifests": 0, "Dallas": 6, "Crew Life": 7}
    act(st, "colours", lane1="Dallas", colour1="")
    assert st.onepager_lane_colours == (("crewlife", 7),)
    got = act(st, "colours", action="default")
    assert got.label == "Bar and milestone colours back to default"
    assert st.onepager_lane_colours == () and timeline(st) == {
        "Flight Manifests": 0,
        "Dallas": 1,
        "Crew Life": 2,
    }


@pytest.mark.parametrize(
    ("params", "said"),
    [
        (
            {"lane1": "Nowhere", "colour1": "Rose"},
            "The swimlane “Nowhere” is not on this slide. Nothing changed.",
        ),
        (
            {"lane1": "Dallas", "colour1": "Pink"},
            "“Pink” is not one of the bar and milestone colours: Blue, Orange, Green, Purple, "
            "Gold, Teal, Rose, Olive, Steel, Brown. Nothing changed.",
        ),
        # the first pair is good, the second is not: NOTHING is taken
        (
            {"lane1": "Dallas", "colour1": "Rose", "lane2": "Crew Life", "colour2": "rose"},
            "“rose” is not one of the bar and milestone colours: Blue, Orange, Green, Purple, "
            "Gold, Teal, Rose, Olive, Steel, Brown. Nothing changed.",
        ),
        ({}, "Choose a colour for a swimlane's bars and milestones. Nothing changed."),
        (
            {"action": "paint", "lane1": "Dallas", "colour1": "Rose"},
            "Say whether to apply the bar and milestone colours or go back to the defaults. "
            "Nothing changed.",
        ),
    ],
)
def test_a_refused_choice_changes_nothing_and_says_why(params: dict[str, str], said: str) -> None:
    st = example()
    act(st, "colours", lane1="Flight Manifests", colour1="Gold")
    steps = len(st.history.labels())
    got = act(st, "colours", **params)
    assert (got.label, got.toast, got.status) == (None, said, "warn")
    assert st.onepager_lane_colours == (("flightmanifests", 4),)
    assert len(st.history.labels()) == steps
    assert st.onepager_msg == said and st.onepager_is_error


def test_undo_and_redo_cover_the_colours() -> None:
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    act(st, "colours", lane1="Dallas", colour1="Brown")
    assert st.history.undo(st) == "Bar and milestone colours changed"
    assert st.onepager_lane_colours == (("dallas", 6),) and timeline(st)["Dallas"] == 6
    assert st.history.undo(st) == "Bar and milestone colours changed"
    assert st.onepager_lane_colours == () and timeline(st)["Dallas"] == 1
    assert st.history.redo(st) == "Bar and milestone colours changed"
    assert timeline(st)["Dallas"] == 6


def test_the_same_choice_again_is_no_step() -> None:
    st = example()
    assert (
        act(st, "colours", lane1="Dallas", colour1="Rose").label
        == "Bar and milestone colours changed"
    )
    steps = len(st.history.labels())
    got = act(st, "colours", lane1="Dallas", colour1="Rose")
    assert got.label is None and len(st.history.labels()) == steps


# ── the rail's plain form (no script) ────────────────────────────────────────────────────────


def test_the_rail_offers_one_list_per_swimlane_drawn_as_a_plain_form() -> None:
    """Format ▸ Bar and milestone colour (a pane since item 12; was "2 · Shape the slide") holds
    ``form#lsColours`` posting to ``/onepager/colours`` (and
    Compare's to ``/onepager-compare/colours``): per swimlane drawn, its name whole in a hidden
    field and a list of the ten colours after "Default (<its place's colour>)", the chosen one
    selected; an Apply button for no script and a Default bar and milestone colours button. The
    form route maps to the ``colours`` action and lands on the form."""
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    rail = lodestar_studio.bar_region(  # PAGE RE-HOMED (item 12): a pane. Was: rail_region
        st, lodestar_studio.timeline_model(st, TODAY, TODAY), st.history
    )
    form = re.search(
        r"<form action=\"/onepager/colours\"[^>]*id=lsColours>(.*?)</form>", rail, re.S
    )
    assert form is not None
    body = form.group(1)
    assert re.findall(r'<input type=hidden name=lane(\d) value="([^"]*)">', body) == [
        ("1", "Flight Manifests"),
        ("2", "Dallas"),
        ("3", "Crew Life"),
    ]
    for n, place in ((1, "Blue"), (2, "Orange"), (3, "Green")):
        select = re.search(rf'<select name="colour{n}".*?</select>', body, re.S)
        assert select is not None
        options = re.findall(r'<option value="([^"]*)"', select.group(0))
        assert options == ["", *NAMES]
        assert f">Default ({place})</option>" in select.group(0)
    assert re.search(r'<option value="Rose" selected>', body)
    assert "name=action value=apply data-ls-nojs" in body and "name=action value=default" in body
    assert server_mod._FORM_ROUTES["/onepager/colours"] == ("colours", "timeline")
    assert server_mod._FORM_ROUTES["/onepager-compare/colours"] == ("colours", "compare")
    assert server_mod._landing("colours", "timeline", {}) == "#lsColours"


# ── the record: format 6 only when a choice applies to the page ───────────────────────────────


def test_format_6_is_written_exactly_when_a_chosen_colour_applies_to_this_page() -> None:
    """With no choice the record is format 2 (the example list carries the Unique-ID column),
    and its bytes are unchanged by a choice for a swimlane the Timeline does not draw. A choice
    for Dallas makes it format 6: ``base`` 2 and ``colours`` [["Dallas", "Rose"]] — every other
    key as before. (MUTANT "format 6 written when nothing used" turns the first half red.)"""
    st = example()
    plain = sp.build_payload(st, "timeline", program=GEN)
    assert plain["lodestar"]["format"] == 2
    assert {"base", "colours"}.isdisjoint(plain["lodestar"])
    st.onepager_lane_colours = (("notonthisslide", 3),)
    assert sp.payload_bytes(sp.build_payload(st, "timeline", program=GEN)) == sp.payload_bytes(
        plain
    )
    st.onepager_lane_colours = ()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    rec = sp.build_payload(st, "timeline", program=GEN)["lodestar"]
    assert (rec["format"], rec["base"], rec["colours"]) == (6, 2, [["Dallas", "Rose"]])
    assert {k: v for k, v in rec.items() if k not in ("format", "base", "colours")} == {
        k: v for k, v in plain["lodestar"].items() if k != "format"
    }


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
def test_format_6_round_trips_on_every_carrier(kind: str) -> None:
    """Rose for Dallas and Olive for Crew Life, exported: each carrier's record restores the
    slide in those colours, and the restore says so. A Compare-only choice in the RESTORING
    session (a swimlane this record does not hold) is kept; one for a swimlane it holds is
    replaced by the record's."""
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose", lane2="Crew Life", colour2="Olive")
    data = _exports(st)[kind]
    into = LodestarState(onepager_lane_colours=(("dallas", 0), ("elsewhere", 9)))
    back, got = _restore(data, kind, into)
    assert got.label == f"Restored from export.{kind}", got.toast
    assert back.onepager_lane_colours == (("crewlife", 7), ("dallas", 6), ("elsewhere", 9))
    assert timeline(back) == {"Flight Manifests": 0, "Dallas": 6, "Crew Life": 7}
    assert got.toast.endswith(" The file's bar and milestone colours were applied (2).")


def test_the_excel_carriers_settings_sheet_names_the_base_format_and_the_colours() -> None:
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    tables = sp.payload_tables(sp.build_payload(st, "timeline", program=GEN))
    rows = dict(tables[0].rows)
    assert rows["format"] == 6 and rows["base format"] == 2
    assert (rows["swimlane colour 1 lane"], rows["swimlane colour 1"]) == ("Dallas", "Rose")


def test_a_deck_that_lost_its_record_keeps_its_colours_from_the_title() -> None:
    """A PowerPoint re-saved without the custom XML part: the Title's alt text carries the
    colours, so the rebuilt slide comes back in them."""
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    back, got = _restore(_without_record(_exports(st)["pptx"]), "pptx")
    assert got.label == "Restored from export.pptx", got.toast
    assert back.onepager_lane_colours == (("dallas", 6),)
    assert timeline(back)["Dallas"] == 6


def test_a_record_without_colours_puts_this_slides_swimlanes_back_to_their_defaults() -> None:
    """An export made with no choice, restored into a session that chose Rose for Dallas and a
    colour for a swimlane this slide does not draw: Dallas is back to its place's colour (the
    slide as exported), the other choice is kept, and the restore says so."""
    data = _exports(example())["xlsx"]
    into = LodestarState(onepager_lane_colours=(("dallas", 6), ("elsewhere", 9)))
    back, got = _restore(data, "xlsx", into)
    assert back.onepager_lane_colours == (("elsewhere", 9),)
    assert got.toast.endswith(sp.COLOURS_DEFAULT)
    # ...and into a session with no choice it says nothing new
    _back, quiet = _restore(data, "xlsx")
    assert "colour" not in quiet.toast


#: What the RELEASED LODESTAR 2.7.0 says of a format-6 export, door by door. DERIVED 2026-12-20
#: (builder A, build 3) from the released archive, never from this tree::
#:
#:     git show 027bfdc4:lodestar/LODESTAR.pyz > LODESTAR.pyz   # LODESTAR 2.7.0, sha256
#:         3da391256b24ccefae9319457ad84fc4eca507280ef436ac51bd7acfa00b590f
#:     python -I derive_270_refusal.py LODESTAR.pyz <this tree's exports of the example list
#:         with Rose chosen for Dallas>
#:
#: — the archive first on ``sys.path`` (``schedule_forensics`` loaded from inside it; VERSION
#: 2.7.0; ``FORMATS`` printed as (1, 2, 4, 5)), each export dropped on 2.7.0's restore door through
#: ``lodestar_actions.perform(..., "upload", kind "restore")``: no label, this sentence, nothing
#: put on the Timeline. The builder's notes (B-A-NOTES.md) keep the script and its run.
REFUSED_BY_2_7_0 = {
    kind: (
        f"Nothing restored from export.{kind}: the record is format 6; this program reads "
        "formats 1, 2, 4 and 5."
    )
    for kind in ("pptx", "pdf", "xlsx")
}


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
def test_lodestar_2_7_refuses_a_format_6_record_by_name(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """2.7.0 refuses a format-6 export BY NAME (the sentence the released archive says, pinned
    above) — it would otherwise drop the colours without a word (P3) — and this tree reading as
    2.7.0 reads, formats 1, 2, 4 and 5, says the very same sentence. (MUTANT "2.7 accepting
    format 6": FORMATS (1, 2, 4, 5, 6) here restores it, and this test is red.)"""
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    data = _exports(st)[kind]
    monkeypatch.setattr(sp, "FORMATS", (1, 2, 4, 5))
    back, got = _restore(data, kind)
    assert got.label is None and got.toast == REFUSED_BY_2_7_0[kind]
    assert back.onepager is None


def _rec_with(change: str) -> dict[str, object]:
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    rec = sp.build_payload(st, "timeline", program=GEN)["lodestar"]
    if change == "no base":
        del rec["base"]
    elif change == "base 6":
        rec["base"] = 6
    elif change == "base 3":
        rec["base"] = 3
    elif change == "no colours":
        rec["colours"] = []
    elif change == "colours on 2":
        rec["format"] = 2
        del rec["base"]
    elif change == "unknown colour":
        rec["colours"] = [["Dallas", "Pink"]]
    elif change == "twice":
        rec["colours"] = [["Dallas", "Rose"], ["dal las", "Teal"]]
    elif change == "not pairs":
        rec["colours"] = [["Dallas"]]
    elif change == "blank lane":
        rec["colours"] = [[" ", "Rose"]]
    elif change == "not a list":
        rec["colours"] = {"Dallas": "Rose"}
    return rec


@pytest.mark.parametrize(
    ("change", "said"),
    [
        ("no base", "the record is format 6 but names no format of its lists this program reads"),
        ("base 6", "the record is format 6 but names no format of its lists this program reads"),
        ("base 3", "the record is format 6 but names no format of its lists this program reads"),
        ("no colours", "the record is format 6 but carries nothing only format 6 carries"),
        (
            "colours on 2",
            # MOVED BY NAME (LODESTAR 2.8.1): WAS "which only format 6 carries" — format 7 does too
            # lead note: 8 too since LODESTAR 2.9; WAS "which only formats 6 and 7 carry"
            # lead note: 9 too since LODESTAR 2.10; WAS "which only formats 6, 7 and 8 carry"
            "the record is format 2 but carries swimlane colours, which only formats 6, 7, 8 and 9 "
            "carry",
        ),
        ("unknown colour", "the record names a swimlane colour this program does not know"),
        ("twice", "the record names one swimlane's colour twice"),
        ("not pairs", "the record's swimlane colours are not pairs of a swimlane and a colour"),
        ("blank lane", "the record's swimlane colours are not pairs of a swimlane and a colour"),
        ("not a list", "the record's swimlane colours are not a list"),
    ],
)
def test_a_format_6_record_no_export_writes_is_refused_by_name(change: str, said: str) -> None:
    rec = _rec_with(change)
    with pytest.raises(sp.PayloadError) as err:
        sp.check_format(rec)
    assert str(err.value).startswith(said)
    # ...and at the restore door, the session untouched
    data = sp.payload_bytes({"lodestar": rec})
    with pytest.raises(sp.PayloadError):
        sp.parse_payload(data)
