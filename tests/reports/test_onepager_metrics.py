"""The One-Pager's advance tables (ADR-0545) — pinned to numbers the module did not produce.

``reports/onepager_metrics.py`` carries one advance per key for the three proportional faces
LODESTAR's slide sets text in, the pairs each face's kerning widens, and ``text_width``, which
promises an UPPER BOUND on what Chromium paints. A table checked against itself proves nothing,
so every expectation here comes from somewhere else:

* ``_CHROMIUM`` — advances MEASURED in Chromium 158.0.8127.36 on 2026-11-30 (SVG ``<text>`` at
  100 px, the vendored WOFF2 loaded, ``getComputedTextLength``), in 1/1000 em. The bound must
  cover every one; where the string has no tightening pair it must equal it.
* hand arithmetic on single glyphs read off the font files' ``hmtx`` (the digits of the two sans
  faces are tabular, 600 each; a space is 236).
* the PDF writer's AFM arithmetic for the two Helvetica faces — the tables this module reuses.

The exhaustive measurement of all 105 keys and all 11,025 ordered pairs per face was run once in
a scratch browser session (the module's docstring records it); a committed browser test of the
same is the later stage's (CONTRACT, D6 proof). The mutation twins at the foot break the table
in memory and require the pins above to go red BY NAME.
"""

from __future__ import annotations

import pytest

from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports import pdf

#: (face, string, Chromium's advance in 1/1000 em, whether the model must EQUAL it — true when
#: the string holds no pair the face tightens and no ligature).
_CHROMIUM: tuple[tuple[str, str, float, bool], ...] = (
    (om.SANS_400, "WWWW MMMM", 7063.0, True),
    (om.SANS_600, "WWWW MMMM", 7309.1, True),
    (om.SANS_400, "(j", 635.0, True),
    (om.SANS_600, "(j", 676.1, True),
    (om.SANS_400, "r\u201d", 895.9, True),
    (om.SANS_600, "g_", 1158.0, True),
    (om.SANS_400, "A  B   C", 3095.0, True),
    (om.SANS_600, "A  B   C", 3157.0, True),
    (om.SANS_400, "Contractor's review (joint)", 11660.9, False),
    (om.SANS_600, "Contractor's review (joint)", 12129.1, False),
    (om.DISPLAY_600, "Contractor's review (joint)", 12710.9, False),
    (om.SANS_400, "Flight Manifests", 7115.0, False),
    (om.SANS_600, "Flight Manifests", 7396.1, False),
    (om.SANS_400, "MISSION OPERATIONS AND COMMUNICATIONS", 21863.0, False),
    (om.SANS_600, "MISSION OPERATIONS AND COMMUNICATIONS", 22444.1, False),
    (om.DISPLAY_600, "MISSION OPERATIONS AND COMMUNICATIONS", 21170.0, False),
    (om.SANS_400, "Uncrewed Lander Campaign (4/20/27 \u2013 6/20/27)", 22103.0, False),
    (om.SANS_600, "Uncrewed Lander Campaign (4/20/27 \u2013 6/20/27)", 22767.0, False),
    (om.DISPLAY_600, "Uncrewed Lander Campaign (4/20/27 \u2013 6/20/27)", 23088.9, False),
    (om.SANS_400, "P.O. Box 77 / AV-8B To Do", 11538.9, False),
    (om.SANS_600, "P.O. Box 77 / AV-8B To Do", 11815.0, False),
    (om.DISPLAY_600, "P.O. Box 77 / AV-8B To Do", 11755.0, False),
    (om.DISPLAY_600, "WWWW MMMM", 7328.9, False),
)
#: Chromium rounds an advance to a fraction of a device pixel: 0.13/1000 em at 100 px.
_TOL = 0.5


def _problems(module: object = om) -> list[str]:
    """Every measured string the model fails to cover, or fails to equal where it must."""
    out = []
    for face, text, measured, exact in _CHROMIUM:
        model = module.width_units(text, face)  # type: ignore[attr-defined]
        if model < measured - _TOL:
            out.append(f"UNDER {face} {text!r}: model {model} < Chromium {measured}")
        if exact and abs(model - measured) > _TOL:
            out.append(f"NOT EXACT {face} {text!r}: model {model} != Chromium {measured}")
    return out


def test_the_bound_covers_every_width_chromium_measured_and_equals_the_untightened_ones() -> None:
    assert _problems() == []
    # and the bound is not slack for the sake of it: the most a tightened string is over-charged
    # here is 3.6% (the display face on a line of kerned capitals and full stops)
    for face, text, measured, _exact in _CHROMIUM:
        assert om.width_units(text, face) <= measured * 1.05, (face, text)


def test_the_key_set_is_ascii_and_ten_typographic_characters_and_every_table_fills_it() -> None:
    assert len(om.KEYS) == 105 and len(set(om.KEYS)) == 105
    assert om.KEYS[:95] == "".join(chr(c) for c in range(0x20, 0x7F))
    assert [f"{ord(c):04X}" for c in om.EXTRA_KEYS] == [
        "00A0",
        "00B7",
        "2013",
        "2014",
        "2018",
        "2019",
        "201C",
        "201D",
        "2026",
        "2212",
    ]
    assert om.TABLE_FACES == (om.SANS_400, om.SANS_600, om.DISPLAY_600)
    for face in om.TABLE_FACES:
        units = [om.advance_units(k, face) for k in om.KEYS]
        assert all(0 < u <= om.UNKNOWN_UNITS[face] for u in units), face


def test_single_glyphs_read_as_the_font_files_have_them() -> None:
    # tabular figures: a date is the same width whatever its digits (both sans faces)
    for face in (om.SANS_400, om.SANS_600):
        assert {om.advance_units(d, face) for d in "0123456789"} == {600}
        assert om.advance_units(" ", face) == om.advance_units("\u00a0", face) == 236
        assert om.advance_units("\u2013", face) == 588  # the en dash between two dates
    assert [om.advance_units("W", f) for f in om.TABLE_FACES] == [891, 949, 892]
    assert [om.advance_units("i", f) for f in om.TABLE_FACES] == [250, 275, 261]
    assert [om.advance_units("@", f) for f in om.TABLE_FACES] == [891, 899, 1017]
    # a name set in the heavier face is wider, glyph for glyph, on ordinary capitals
    assert all(om.advance_units(c, om.SANS_600) > om.advance_units(c, om.SANS_400) for c in "AEMNS")


def test_a_swimlane_name_is_the_sum_of_its_glyphs_at_its_size() -> None:
    # D 689 + a 559 + l 294 + l 294 + a 559 + s 499 = 2894 units; at 12 pt, 34.728 pt
    assert om.width_units("Dallas", om.SANS_600) == 2894
    assert om.text_width("Dallas", 12.0, om.SANS_600) == pytest.approx(34.728)
    # the old model said 6 x 12 x 0.52 = 37.44 for ANY six letters; six capitals W are 68.3
    assert om.text_width("WWWWWW", 12.0, om.SANS_600) == pytest.approx((6 * 949 + 5 * 3) * 0.012)


def test_a_pair_the_face_widens_is_charged_and_a_pair_it_tightens_is_not_credited() -> None:
    assert om.widening_units("(", "j", om.SANS_600) == 64
    assert om.widening_units("r", "\u2019", om.SANS_400) == 55
    assert om.widening_units("\\", "j", om.DISPLAY_600) == 70
    assert om.width_units("(j", om.SANS_600) == 337 + 275 + 64
    # "To" is tightened by 65 units in Chromium; the bound keeps the plain sum
    assert om.widening_units("T", "o", om.SANS_400) == 0
    assert om.width_units("To", om.SANS_400) == 572 + 560
    for face in om.TABLE_FACES:
        for text in ("Contractor's review (joint)", "A.V.", "f\u201d", "g_j"):
            plain = sum(om.advance_units(c, face) for c in text)
            assert om.width_units(text, face) >= plain, (face, text)


def test_no_widening_pair_is_listed_twice_or_names_a_character_outside_the_keys() -> None:
    for face in om.TABLE_FACES:
        rows = om._WIDEN_ROWS[face]
        pairs = [a + b for lefts, rights, _units in rows for a in lefts for b in rights]
        assert len(pairs) == len(set(pairs)), face  # a repeat would silently win or lose
        assert set("".join(pairs)) <= set(om.KEYS), face
        assert all(units > 0 for _l, _r, units in rows), face
    assert [len(om._WIDEN[f]) for f in om.TABLE_FACES] == [437, 434, 40]


def test_a_character_outside_the_keys_is_charged_the_widest_the_face_can_paint() -> None:
    assert om.UNKNOWN_UNITS == {om.SANS_400: 1015, om.SANS_600: 1024, om.DISPLAY_600: 1017}
    for face in om.TABLE_FACES:
        assert om.advance_units("\u00e9", face) == om.UNKNOWN_UNITS[face]  # measured 549 to 581
        assert om.width_units("caf\u00e9", face) == (
            sum(om.advance_units(c, face) for c in "caf") + om.UNKNOWN_UNITS[face]
        )
        assert max(om.advance_units(k, face) for k in om.KEYS) <= om.UNKNOWN_UNITS[face]


def test_mono_is_six_tenths_of_an_em_for_every_character_and_tracking_is_added_per_glyph() -> None:
    assert om.text_width("slipped 1 \u00b7 unchanged 1", 6.0, om.MONO) == pytest.approx(23 * 3.6)
    assert om.text_width("\u2192", 10.0, om.MONO) == pytest.approx(6.0)
    # the year label: 7 px, letter-spacing 0.8 px — four digits are 4 x (4.2 + 0.8)
    assert om.text_width("2027", 7.0, om.MONO, track=0.8) == pytest.approx(20.0)
    assert om.text_width("NEW", 14.0, om.MONO, track=0.4) == pytest.approx(3 * 8.4 + 1.2)
    # a tab or a line break inside a run is a space, in every face
    assert om.width_units("a\tb\nc", om.SANS_400) == om.width_units("a b c", om.SANS_400)


def test_the_helvetica_faces_are_the_pdf_writers_own_tables_and_the_larger_face_wins() -> None:
    for text in ("Flight Manifests", "MISSION OPERATIONS", "Boots 2 (3/28/28 \u2013 5/15/28)"):
        assert om.text_width(text, 9.0, om.HELVETICA) == pdf.text_width(text, 9.0)
        assert om.text_width(text, 9.0, om.HELVETICA_BOLD) == pdf.text_width(text, 9.0, True)
        both = (om.SANS_600, om.HELVETICA_BOLD)
        assert om.widest(text, 9.0, both) == max(om.text_width(text, 9.0, f) for f in both)
    # neither face is always the wider one — which is why a layout must ask for both
    assert om.text_width("Dallas", 12.0, om.HELVETICA_BOLD) > om.text_width(
        "Dallas", 12.0, om.SANS_600
    )
    assert om.text_width("WWWW", 12.0, om.HELVETICA_BOLD) < om.text_width("WWWW", 12.0, om.SANS_600)


def test_an_unknown_face_is_refused_by_name() -> None:
    for call in (
        lambda: om.text_width("x", 10.0, "calibri"),
        lambda: om.advance_units("x", om.MONO),
        lambda: om.widening_units("a", "b", om.HELVETICA),
    ):
        with pytest.raises(ValueError, match="no advance table"):
            call()


# ── mutation twins: break the table in memory, the pins above must name it ─────────────────────


class _Mutant:
    """``onepager_metrics`` with one table swapped — ``width_units`` re-run over the swap."""

    def __init__(self, *, advance: dict[str, dict[str, int]], widen: dict[str, dict[str, int]]):
        self._advance, self._widen = advance, widen

    def width_units(self, text: str, face: str) -> int:
        adv, widen = self._advance[face], self._widen[face]
        total = sum(adv.get(ch, om.UNKNOWN_UNITS[face]) for ch in text)
        return total + sum(widen.get(text[i : i + 2], 0) for i in range(len(text) - 1))


def test_mutation_the_twin_reproduces_the_module_so_its_reds_are_the_tables() -> None:
    twin = _Mutant(advance=om._ADVANCE, widen=om._WIDEN)
    assert _problems(twin) == []


def test_mutation_without_the_widening_pairs_the_bound_falls_under_chromium() -> None:
    """The plan's first model — the plain advance sum — is NOT a bound: the pairs carry it."""
    plain = _Mutant(advance=om._ADVANCE, widen={f: {} for f in om.TABLE_FACES})
    found = _problems(plain)
    assert any(p.startswith("UNDER sans-600 '(j'") for p in found), found
    assert any(p.startswith("UNDER sans-400 'WWWW MMMM'") for p in found), found
    assert any("Contractor's review (joint)" in p and p.startswith("UNDER") for p in found), found


def test_mutation_the_old_flat_factor_is_under_on_capitals_and_a_wrong_glyph_is_named() -> None:
    flat = {f: dict.fromkeys(om.KEYS, 520) for f in om.TABLE_FACES}  # CHAR_W = 0.52
    found = _problems(_Mutant(advance=flat, widen=om._WIDEN))
    assert any(
        p.startswith("UNDER sans-600 'MISSION OPERATIONS AND COMMUNICATIONS'") for p in found
    )
    narrow_w = {f: {**om._ADVANCE[f], "W": om._ADVANCE[f]["W"] - 9} for f in om.TABLE_FACES}
    found = _problems(_Mutant(advance=narrow_w, widen=om._WIDEN))
    assert any(p.startswith("UNDER sans-400 'WWWW MMMM'") for p in found), found
    wide_w = {f: {**om._ADVANCE[f], "W": om._ADVANCE[f]["W"] + 9} for f in om.TABLE_FACES}
    found = _problems(_Mutant(advance=wide_w, widen=om._WIDEN))
    assert any(p.startswith("NOT EXACT sans-600 'WWWW MMMM'") for p in found), found
