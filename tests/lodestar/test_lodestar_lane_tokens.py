"""LODESTAR 2.8, item 11: the page paints a swimlane in the SAME colour the exports paint.

Plan A190's premise P5 fell: the page painted six ``--viz-N`` hues (``PAL = [3, 1, 2, 5, 4, 6]``)
where the PowerPoint and the PDF paint ten (``reports.pptx.LANE_PALETTE``) — only colour 0 was of
the same family. The operator chose "the screen matches the export". So ``lodestar_tokens.css``
carries ten ``--lane-N`` tokens per view, ``N = colour + 1``, with ``-contrast`` (the ink of a text
set inside the bar), and ``lodestar_slide.js`` paints colour ``c`` as ``--lane-{c % 10 + 1}``.

The rules, recomputed here from the sheet and the exporters' palette (the arithmetic — WCAG 2's
relative luminance and ratio, G19's three inks — is the bar-ink module's, typed from WCAG 2 there,
never imported from the product):

* **Bright and print** carry ``LANE_PALETTE`` EXACTLY.
* **Dark, High contrast and Console** carry a LIGHTER SHADE of the same hue (P6: three export
  hues fall under 3:1 on the dark ground): the hue mixed toward white by the least whole percent
  ``k`` (``0`` where the hue already does) that reaches 3:1 against the view's slide ground, its
  16 % lane band and its void, with an inside ink of 4.5:1 — per channel
  ``(c * (100 - k) + 255 * k + 50) // 100``.
* Every view: ``-contrast`` is the highest-contrast of G19's three inks and reaches 4.5:1 on the
  bar.
* **The finished part is ONE colour a view** (LODESTAR 2.10, R-A196-1: the operator wants the %
  complete "uniformly shown the same way in all swimlanes in the same color"): ``--done-part``, a
  neutral, and ``--done-opposite``, the mark at its end, the letters over it and the ground of the
  number. The two are 4.5:1 and more from each other; the part is 2.5:1 from every bar, the opposite
  3:1; in Bright and print they are the exports' own two.

Each check names any view and colour that breaks it; the ``test_mutation_*`` twins break the
sheet in memory and see the same check go red by name.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence

import pytest

from schedule_forensics.reports import pdf, pptx
from schedule_forensics.reports.pptx import LANE_PALETTE
from web.test_onepager_bar_ink import (
    AA,
    MARK,
    STATIC,
    Colour,
    _colour,
    _hex,
    _over,
    _value,
    candidates,
    lodestar_views,
    ratio,
)

CSS = STATIC / "lodestar_tokens.css"
VIEWS = (
    "lodestar:dark",
    "lodestar:bright",
    "lodestar:contrast",
    "lodestar:console",
    "lodestar:print",
)
DARK = ("lodestar:dark", "lodestar:contrast", "lodestar:console")
EXACT = ("lodestar:bright", "lodestar:print")
#: WCAG 2.1 1.4.11: a bar is a graphic, seen at 3:1 against what it is drawn on.
GRAPHIC = 3.0
#: a swimlane's band: its hue at 16 % over the slide (lodestar_studio.css .lss-band). Was 7 % until
#: the operator's report of 2026-12-21 ("The swimlane colors don't carry accross the page"); the
#: name block's is 28 % (was 16 %). TYPED here: ``test_the_band_strengths…`` holds the exports and
#: the sheet to them.
BAND, NAME_BLOCK = 0.16, 0.28
#: The finished part is told apart from every bar by this at least. lead note: WAS 1.05:1, all that
#: a shade of the bar's own colour could keep (``SEPARATION`` in the bar-ink module).
APART = 2.5
#: The one look on paper, typed from R-A196-1: the finished part and its opposite.
ON_PAPER = ("#1A1A1A", "#FFFFFF")


def _views(css: str | None = None) -> dict[str, list[dict[str, str]]]:
    views = lodestar_views(css if css is not None else CSS.read_text(encoding="utf-8"))
    return {v: views[v] for v in VIEWS}


def _hexc(h: str) -> Colour:
    return (float(int(h[0:2], 16)), float(int(h[2:4], 16)), float(int(h[4:6], 16)), 1.0)


def _toward_white(c: Colour, k: int) -> Colour:
    """``c`` mixed ``k`` whole percent toward white, each channel rounded half-up."""
    r, g, b = ((int(x) * (100 - k) + 255 * k + 50) // 100 for x in c[:3])
    return (float(r), float(g), float(b), 1.0)


def _grounds(chain: Sequence[Mapping[str, str]], hue: Colour) -> float:
    """The LOWEST ratio of ``hue`` against the view's slide ground, its lane band (the hue at 16 %
    over that ground) and its void."""
    ground = _colour(_value("--bg-panel", chain))
    void = _colour(_value("--bg-void", chain))
    band = _over((hue[0], hue[1], hue[2], BAND), ground)
    return min(ratio(hue, ground), ratio(hue, band), ratio(hue, void))


def _best_ink(view: str, chain: Sequence[Mapping[str, str]], hue: Colour) -> float:
    return max(ratio(ink, hue) for ink in candidates(view, chain))


def lanes(
    views: Mapping[str, Sequence[Mapping[str, str]]],
) -> list[tuple[str, int, Colour, Colour]]:
    """``(view, N, hue, inside ink)`` for the ten lanes of every view."""
    return [
        (
            view,
            n,
            _colour(_value(f"--lane-{n}", chain)),
            _colour(_value(f"--lane-{n}-contrast", chain)),
        )
        for view, chain in views.items()
        for n in range(1, 11)
    ]


def not_the_export(views: Mapping[str, Sequence[Mapping[str, str]]]) -> set[str]:
    """Bright and print: the ``view-N`` whose hue is not ``LANE_PALETTE[N - 1]`` exactly."""
    return {
        f"{view}-{n}"
        for view, n, hue, _ink in lanes(views)
        if view in EXACT and _hex(hue) != "#" + LANE_PALETTE[n - 1]
    }


def done_look(chain: Sequence[Mapping[str, str]]) -> tuple[str, str]:
    """A view's finished part and its opposite, each as WRITTEN in the block that decides it."""
    part, opposite = (
        next(b[token] for b in chain if token in b) for token in ("--done-part", "--done-opposite")
    )
    return part, opposite


def bad_looks(views: Mapping[str, Sequence[Mapping[str, str]]]) -> dict[str, str]:
    """What is wrong with the finished part's one look, by view, or by ``view-N`` where a
    swimlane's colour is what it fails against."""
    out: dict[str, str] = {}
    for view, chain in views.items():
        written = done_look(chain)
        if not all(re.fullmatch(r"#[0-9A-F]{6}", w) for w in written):
            out[view] = f"not two literal colours: {written}"
            continue
        part, opposite = map(_colour, written)
        light = ratio(part, (0.0, 0.0, 0.0, 1.0)) > ratio(part, (255.0, 255.0, 255.0, 1.0))
        if view in EXACT and written != ON_PAPER:
            out[view] = f"{written} is not what the exports paint"
        elif max(part[:3]) - min(part[:3]) > 12:
            out[view] = f"{written[0]} is no neutral: it reads as a swimlane's colour"
        elif (view in DARK) != light:
            out[view] = f"{written[0]} is {'light' if light else 'dark'} in this view"
        elif ratio(opposite, part) < AA:
            out[view] = f"a letter over the part has {ratio(opposite, part):.2f}:1"
    for view, n, hue, _ink in lanes(views):
        if view in out:
            continue
        part, opposite = map(_colour, done_look(views[view]))
        if ratio(part, hue) < APART:
            out[f"{view}-{n}"] = f"the part is {ratio(part, hue):.2f}:1 from its bar"
        elif ratio(opposite, hue) < MARK:
            out[f"{view}-{n}"] = f"the mark is {ratio(opposite, hue):.2f}:1 from its bar"
    return out


def not_the_shade(views: Mapping[str, Sequence[Mapping[str, str]]]) -> set[str]:
    """The dark views: the ``view-N`` whose hue is not ``LANE_PALETTE[N - 1]`` mixed toward white
    by the LEAST whole percent that reaches 3:1 on every ground and 4.5:1 inside."""
    out = set()
    for view, n, hue, _ink in lanes(views):
        if view not in DARK:
            continue
        chain = views[view]
        want = None
        for k in range(101):
            shade = _toward_white(_hexc(LANE_PALETTE[n - 1]), k)
            if _grounds(chain, shade) >= GRAPHIC and _best_ink(view, chain, shade) >= AA:
                want = shade
                break
        if want is None or _hex(hue) != _hex(want):
            out.add(f"{view}-{n}")
    return out


def unseen_bars(views: Mapping[str, Sequence[Mapping[str, str]]]) -> dict[str, float]:
    """The dark views' ``view-N`` whose bar is under 3:1 against a ground it is drawn on."""
    found = {
        f"{view}-{n}": _grounds(views[view], hue)
        for view, n, hue, _ink in lanes(views)
        if view in DARK
    }
    return {k: r for k, r in found.items() if r < GRAPHIC}


def bad_inks(views: Mapping[str, Sequence[Mapping[str, str]]]) -> dict[str, str]:
    """The ``view-N`` whose inside ink is not G19's highest of three, or under 4.5:1 on its bar —
    with what is wrong. lead note: it asked the same of the bar's finished tone, and THE TONE RULE;
    over the finished part a letter takes the opposite now (:func:`bad_looks`)."""
    out: dict[str, str] = {}
    for view, n, hue, ink in lanes(views):
        best = _best_ink(view, views[view], hue)
        if abs(ratio(ink, hue) - best) > 1e-9:
            out[f"{view}-{n}"] = f"ink {ratio(ink, hue):.2f}:1, not the best {best:.2f}"
        elif best < AA:
            out[f"{view}-{n}"] = f"no ink reaches 4.5:1 ({best:.2f})"
    return out


# ── the tests ─────────────────────────────────────────────────────────────────────────────────


# lead note: RENAMED (LODESTAR 2.10). Was: ..._with_their_inks_and_tones, each hue's own ``-done``
# among them; the finished part is one colour a view and ``bad_looks`` holds how it is written.
def test_every_view_carries_ten_lane_colours_with_their_inks() -> None:
    """Five views (four and print) by ten colours, each ``--lane-N`` / ``-contrast`` a colour this
    module reads; every hue WRITTEN as a literal ``#RRGGBB`` in the block that decides it (the
    exports' values carry without a browser)."""
    views = _views()
    assert len(lanes(views)) == 50
    for view, chain in views.items():
        for n in range(1, 11):
            written = next(b[f"--lane-{n}"] for b in chain if f"--lane-{n}" in b)
            assert re.fullmatch(r"#[0-9A-F]{6}", written), (view, n, written)


def test_bright_and_print_paint_the_exporters_palette_exactly() -> None:
    """P5's remedy: in Bright and print colour ``c`` is ``LANE_PALETTE[c]``, what the PowerPoint and
    the PDF paint."""
    assert not_the_export(_views()) == set()


def test_the_finished_part_is_one_colour_in_every_swimlane_of_every_view() -> None:
    """R-A196-1, in the four views and in print, against all ten swimlane colours; and the exports'
    two constants are the typed ones, one pair for both writers."""
    assert bad_looks(_views()) == {}
    assert ("#" + pptx.DONE_PART, "#" + pptx.DONE_OPPOSITE) == ON_PAPER
    assert (pdf.DONE_PART, pdf.DONE_OPPOSITE) == (pptx.DONE_PART, pptx.DONE_OPPOSITE)
    for view, chain in _views().items():  # decided in the view's own block, never inherited
        assert {"--done-part", "--done-opposite"} <= set(chain[0]), view


def test_the_dark_views_paint_the_least_lighter_shade_that_is_seen() -> None:
    """P6's remedy, by its stated method, on every colour of Dark, High contrast and Console:
    the shade is recomputed here and must be the one written; each reaches 3:1 on every ground.
    The colours already seen there (k = 0) are the export hue itself."""
    views = _views()
    assert not_the_shade(views) == set()
    assert unseen_bars(views) == {}
    lightened = {
        f"{view}-{n}"
        for view, n, hue, _i in lanes(views)
        if view in DARK and _hex(hue) != "#" + LANE_PALETTE[n - 1]
    }
    # the lead's measurement (P6): 2E5C9A, 7B3F9E and A0334F fall under 3:1 on the dark ground
    assert {"lodestar:dark-1", "lodestar:dark-4", "lodestar:dark-7"} <= lightened


def test_every_text_inside_a_bar_keeps_the_rule() -> None:
    assert bad_inks(_views()) == {}


def test_the_ten_colours_are_still_ten_distinct_ones_in_every_view() -> None:
    for view, chain in _views().items():
        hues = {_hex(_colour(_value(f"--lane-{n}", chain))) for n in range(1, 11)}
        assert len(hues) == 10, view


def test_the_painter_paints_lane_tokens_from_the_colour_index() -> None:
    """The slide's painter names ``--lane-N`` from the lane's ``color`` modulo ten — never the
    six ``--viz-N`` hues it painted before 2.8 (the browser sweeps measure what it paints)."""
    js = (STATIC / "lodestar_slide.js").read_text(encoding="utf-8")
    assert "--viz-" not in js and not re.search(r"\bPAL\b", js)
    assert re.search(
        r"function laneNo\(c\) \{ return \(\(c % LANES\) \+ LANES\) % LANES \+ 1; \}", js
    )
    assert "var LANES = 10;" in js


def band_strengths(css: str) -> tuple[float, float]:
    """A swimlane's band and its name block as the studio sheet SHOWS them: the name block is
    painted over the band, so what is seen is the two opacities composed."""
    found = [
        re.findall(rf"\.{c}\{{fill-opacity:([.0-9]+)\}}", css) for c in ("lss-band", "lss-namebg")
    ]
    assert [len(f) for f in found] == [1, 1], found
    band, block = float(found[0][0]), float(found[1][0])
    return band, round(1 - (1 - band) * (1 - block), 4)


def test_the_band_strengths_are_the_same_on_the_page_and_in_the_exports() -> None:
    """The operator approved 16 % across the chart and 28 % behind the name (2026-12-21): one pair
    of numbers, on the page, in the PowerPoint and in the PDF (the PDF writer imports the pair)."""
    css = (STATIC / "lodestar_studio.css").read_text(encoding="utf-8")
    assert band_strengths(css) == (BAND, NAME_BLOCK) == (pptx.BAND_TINT, pptx.NAME_TINT)
    assert (pdf.BAND_TINT, pdf.NAME_TINT) == (BAND, NAME_BLOCK)
    # the mutation twin: the page left at 2.7's strengths is named
    old = css.replace(".lss-band{fill-opacity:.16}", ".lss-band{fill-opacity:.07}")
    assert old != css and band_strengths(old) != (BAND, NAME_BLOCK)


def test_in_bright_and_print_every_bar_is_seen_against_its_outline() -> None:
    """Bright and print keep the exports' exact hues, so Gold is 2.76:1 on its own 16 % band. Every
    bar and milestone is outlined in the slide's ground (``--bg-panel``; the exports outline them in
    white), and the outline is what the bar stands against: 3:1 there, for all ten."""
    css = (STATIC / "lodestar_studio.css").read_text(encoding="utf-8")
    assert re.search(r"\.lss-item \.lss-shape\{stroke:var\(--bg-panel\);stroke-width:\.5\}", css)
    views = _views()
    seen = {
        f"{view}-{n}": ratio(hue, _colour(_value("--bg-panel", views[view])))
        for view, n, hue, _i in lanes(views)
        if view in EXACT
    }
    assert min(seen.values()) >= GRAPHIC and len(seen) == 20, seen


#: R-A192-1: what each view's Grey background is SEEN as — the exports' own grey in Bright and in
#: print; in a dark view the strongest that keeps every swimlane hue at 3:1 on it.
GREY = {
    "lodestar:dark": "#181E29",
    "lodestar:bright": "#E2E2E2",
    "lodestar:contrast": "#121212",
    "lodestar:console": "#101B1D",
    "lodestar:print": "#E2E2E2",
}


def grey_ground(chain: Sequence[Mapping[str, str]]) -> Colour:
    """A Grey swimlane as the sheet says it is seen: the alpha token over the slide's ground."""
    return _over(_colour(_value("--lane-ground-grey", chain)), _colour(_value("--bg-panel", chain)))


def unseen_on_grey(views: Mapping[str, Sequence[Mapping[str, str]]]) -> set[str]:
    """The ``view-N`` whose bar is under 3:1 on its view's Grey."""
    return {
        f"{view}-{n}"
        for view, n, hue, _i in lanes(views)
        if ratio(hue, grey_ground(views[view])) < GRAPHIC
    }


def test_every_view_has_the_ruled_grey_and_a_bar_on_it_is_seen() -> None:
    """LODESTAR 2.8.1's Grey background, in all FIVE blocks: within one step a channel of the ruled
    colour (Chromium rounds the alpha to 8 bits; ``test_lodestar_lane_grounds_browser`` holds the
    pixels exactly), an ALPHA (the month lines show through it), every hue at 3:1 or more — but Gold
    in Bright and print (2.51:1), which its white outline carries, as on its own band — and the
    muted ink at 4.5:1. Bright and print are the PowerPoint's and the PDF's own grey."""
    views = _views()
    for view, chain in views.items():
        got, want = grey_ground(chain), _hexc(GREY[view][1:])
        assert max(abs(a - b) for a, b in zip(got[:3], want[:3], strict=True)) < 1, (view, got)
        assert _colour(_value("--lane-ground-grey", chain))[3] < 0.2, view
        assert ratio(_colour(_value("--text-muted", chain)), got) >= AA, view
        # the line between two swimlanes is seen on the slide's ground (lead note: 1.5:1 and more
        # than the page's own faint divider until LODESTAR 2.9, which took that divider away)
        ground = _colour(_value("--bg-panel", chain))
        rule = _over(_colour(_value("--lane-divider", chain)), ground)
        assert ratio(rule, ground) >= AA, view
        if view in EXACT:
            assert _hex(got) == "#" + pptx.LANE_GROUND["Grey"] and _hex(ground) == "#FFFFFF"
            assert _value("--lane-divider", chain) == "#" + pptx.LANE_DIVIDER == "#5B6675"
    assert pptx.LANE_GROUND == {"White": "FFFFFF", "Grey": "E2E2E2"}
    assert unseen_on_grey(views) == {"lodestar:bright-5", "lodestar:print-5"}


def test_mutation_a_stronger_grey_in_a_dark_view_is_named() -> None:
    """6 % of white in place of the ruled grey: bars fall under 3:1, in each dark view."""
    css = CSS.read_text(encoding="utf-8")
    for block, view in (
        (":root {\n  /* ---- Base ramp", "lodestar:dark"),
        ('[data-theme="contrast"]', "lodestar:contrast"),
        ('[data-theme="console"]', "lodestar:console"),
    ):
        twin = _views(_replaced(css, block, "--lane-ground-grey", "rgba(255, 255, 255, 0.06)"))
        named = {n for n in unseen_on_grey(twin) if n.startswith(view + "-")}
        assert named, view


# ── mutation twins (in memory) ───────────────────────────────────────────────────────────────


def _replaced(css: str, block: str, token: str, value: str) -> str:
    start = css.index(block)
    found = re.compile(re.escape(token) + r":\s*[^;]+;").search(css, start)
    assert found is not None, (block, token)
    return css[: found.start()] + f"{token}: {value};" + css[found.end() :]


def test_mutation_bright_painting_a_dark_views_shade_is_named() -> None:
    css = CSS.read_text(encoding="utf-8")
    twin = _replaced(css, '[data-theme="bright"]', "--lane-1", "#456EA5")
    assert not_the_export(_views(twin)) == {"lodestar:bright-1"}


def test_mutation_the_dark_view_painting_the_export_hue_is_named() -> None:
    """The exact export hue 2E5C9A in Dark: 2.87:1 or less on its ground — named by the floor
    AND by the method."""
    css = CSS.read_text(encoding="utf-8")
    twin = _replaced(css, ":root {\n  /* ---- Base ramp", "--lane-1", "#2E5C9A")
    views = _views(twin)
    assert set(unseen_bars(views)) == {"lodestar:dark-1"}
    assert "lodestar:dark-1" in not_the_shade(views)


def test_mutation_a_shade_lighter_than_it_need_be_is_named() -> None:
    """One whole percent past the least: the floors still hold, the method names it."""
    css = CSS.read_text(encoding="utf-8")
    shade = _hex(_toward_white(_hexc(LANE_PALETTE[0]), 12))
    views = _views(_replaced(css, ":root {\n  /* ---- Base ramp", "--lane-1", shade))
    assert unseen_bars(views) == {} and not_the_shade(views) == {"lodestar:dark-1"}


@pytest.mark.parametrize(
    ("block", "token", "value", "named"),
    [
        ('[data-theme="console"]', "--lane-2-contrast", "#FFFFFF", "lodestar:console-2"),
        ("@media print {", "--lane-5-contrast", "#FFFFFF", "lodestar:print-5"),
    ],
)
def test_mutation_an_ink_off_the_rule_is_named(
    block: str, token: str, value: str, named: str
) -> None:
    css = CSS.read_text(encoding="utf-8")
    assert set(bad_inks(_views(_replaced(css, block, token, value)))) == {named}


ROOT = ":root {\n  /* ---- Base ramp"


@pytest.mark.parametrize(
    ("block", "token", "value", "named"),
    [
        # another colour than the exports'; a colour in place of a neutral; dark in a dark view
        ('[data-theme="bright"]', "--done-part", "#1C2330", {"lodestar:bright"}),
        ("@media print {", "--done-opposite", "#FDFDFD", {"lodestar:print"}),
        ('[data-theme="console"]', "--done-part", "#CDEDF3", {"lodestar:console"}),
        (ROOT, "--done-part", "#1A1A1A", {"lodestar:dark"}),
        # one that points at another token, so the exports could not carry it
        ('[data-theme="contrast"]', "--done-part", "var(--lane-1)", {"lodestar:contrast"}),
        # a letter over the part, and the mark, that cannot be read against it
        (ROOT, "--done-opposite", "#9AA3AF", {"lodestar:dark"}),
        # near to the one lightest bar, Gold; and a mark near to every darker one
        (ROOT, "--done-part", "#D8DADF", {"lodestar:dark-5"}),
        (
            '[data-theme="contrast"]',
            "--done-opposite",
            "#3A3A3A",
            {f"lodestar:contrast-{n}" for n in (1, 2, 3, 4, 6, 7, 8, 9, 10)},
        ),
    ],
)
def test_mutation_a_finished_part_off_the_one_look_is_named(
    block: str, token: str, value: str, named: set[str]
) -> None:
    css = CSS.read_text(encoding="utf-8")
    assert set(bad_looks(_views(_replaced(css, block, token, value)))) == named
