"""Flags G9 and G19 (LODESTAR 2.4): a text INSIDE a One-Pager bar is set in that bar's CONTRAST ink.

The operator asked for a bar's start date "in a contrasting font color to the bar so that it is
easily visible" (2026-12-01); the build contract's flag G9 makes it a rule for EVERY text inside a
bar — a date run or the item's name — in every painter, and G19 (2026-12-02) gives it THREE
candidates: the view's dark label ink, white, and the view's DARKEST ink (``--ink-darkest``:
``#000000`` where the view is light). The rule, one for all five painters: of the three, the ink
with the HIGHEST WCAG 2 contrast ratio against the bar's fill; it must reach 4.5:1, and a hue and
view on which no candidate does FAILS here, by view and hue — never accepted silently. (With two
candidates four pairs fell short: LODESTAR's Bright green and its print, Polaris² daylight's
orange and teal — the print palette's own hues, so the exports met the same two.)

"The view's dark label ink" is the darker of two inks each view already has: the ink 2.2 set
inside a bar (LODESTAR ``--accent-contrast``; Polaris² ``--panel``, the slide's ground) and its
label ink (``--text-primary``; ``--ink``). In the dark views that is 2.2's own inside ink; where
2.2 set white inside a bar (LODESTAR's Bright view and its print, Polaris²'s daylight) it is the
label ink — exactly as the exports' print table pairs their label ink with white. "The view's
darkest ink" is black in a LIGHT view (its ground's relative luminance over one half: Bright, print,
daylight) and, in a DARK one, its dark label ink itself (the lead's flag reads "#000000 where the
view is light"; a dark view's darkest text ink — LODESTAR's ``--text-inverse`` — IS that ink), so
black never replaces the near-black a dark view already sets on its bars.

The browser painters do not compute an ink: each sets ``--bar-ink`` on an item's group to the
token of its hue — ``--viz-N-contrast`` (``lodestar_tokens.css``: the four views and print) or
``--lane-N-ink`` (``sf-themes.css``: the four themes) — and the sheets set every inside text in
it. This module reads those tokens from the sheets the browsers load and recomputes every pair;
the arithmetic (relative luminance, ``(L1 + 0.05) / (L2 + 0.05)``) is typed here from WCAG 2,
not imported. That the painters USE the tokens is measured in the browser (the contrast sweep
of ``tests/lodestar/test_lodestar_studio_browser.py``; ``test_onepager_page_space_browser.py``).
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest

STATIC = Path(__file__).resolve().parents[2] / "src" / "schedule_forensics" / "web" / "static"

Colour = tuple[float, float, float, float]
WHITE: Colour = (255.0, 255.0, 255.0, 1.0)
AA = 4.5

BLACK: Colour = (0.0, 0.0, 0.0, 1.0)
#: The ground a slide is painted on, per program: what makes a view LIGHT (G19's darkest ink is
#: black there) or dark.
GROUND = {"lodestar": "--bg-panel", "polaris": "--panel"}


# ── the sheets, read ──────────────────────────────────────────────────────────────────────────


def _decls(body: str) -> dict[str, str]:
    out = {}
    for part in body.split(";"):
        name, sep, value = part.partition(":")
        if sep and name.strip().startswith("--"):
            out[name.strip()] = " ".join(value.split())
    return out


def _rules(css: str) -> list[tuple[str, dict[str, str]]]:
    """``(selector, custom properties)`` of every rule; a rule inside ``@media print`` has its
    selector prefixed ``print|``."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out: list[tuple[str, dict[str, str]]] = []
    nested = r"@media\s+print\s*\{((?:[^{}]*\{[^{}]*\})*[^{}]*)\}"
    for media in re.finditer(nested, css):
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", media.group(1)):
            out.append(("print|" + " ".join(sel.split()), _decls(body)))
    rest = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", rest):
        out.append((" ".join(sel.split()), _decls(body)))
    return out


def _value(name: str, chain: Sequence[Mapping[str, str]], depth: int = 0) -> str:
    """A custom property's value in a view: the first block of ``chain`` that declares it,
    ``var(--x)`` followed to the end."""
    for block in chain:
        if name in block:
            ref = re.fullmatch(r"var\((--[\w-]+)\)", block[name])
            return _value(ref.group(1), chain, depth + 1) if ref and depth < 20 else block[name]
    raise KeyError(f"{name} is declared in no block of this view")


def _colour(value: str) -> Colour:
    hexa = re.fullmatch(r"#([0-9a-fA-F]{6})", value)
    if hexa:
        h = hexa.group(1)
        return (float(int(h[0:2], 16)), float(int(h[2:4], 16)), float(int(h[4:6], 16)), 1.0)
    fn = re.fullmatch(r"rgba?\(([^)]*)\)", value)
    if fn:
        parts = [float(x) for x in fn.group(1).split(",")]
        return (parts[0], parts[1], parts[2], parts[3] if len(parts) > 3 else 1.0)
    raise ValueError(f"not a colour this test reads: {value!r}")


def lodestar_views(css: str) -> dict[str, list[dict[str, str]]]:
    """LODESTAR's four views and its print, each as the blocks that decide a token there."""
    rules = _rules(css)
    root: dict[str, str] = {}
    for sel, decls in rules:
        if sel == ":root":
            root.update(decls)

    def view(name: str) -> list[dict[str, str]]:
        return [d for s, d in rules if s == f'[data-theme="{name}"]'] + [root]

    printed = [d for s, d in rules if s.startswith("print|") and "--viz-1" in d]
    return {
        "lodestar:dark": [root],
        "lodestar:bright": view("bright"),
        "lodestar:contrast": view("contrast"),
        "lodestar:console": view("console"),
        "lodestar:print": [*printed, root],
    }


def polaris_views(css: str) -> dict[str, list[dict[str, str]]]:
    """Polaris²'s four themes."""
    rules = _rules(css)
    return {
        f"polaris:{t}": [d for s, d in rules if s == f"html[data-theme={t}]"]
        for t in ("console", "daylight", "apollo", "jarvis")
    }


# ── WCAG 2, typed here ────────────────────────────────────────────────────────────────────────


def _luminance(c: Colour) -> float:
    def channel(v: float) -> float:
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    return 0.2126 * channel(c[0]) + 0.7152 * channel(c[1]) + 0.0722 * channel(c[2])


def _over(top: Colour, under: Colour) -> Colour:
    """``top`` painted over an opaque ``under`` (a translucent ink is seen mixed with the bar)."""
    a = top[3]
    return (
        top[0] * a + under[0] * (1 - a),
        top[1] * a + under[1] * (1 - a),
        top[2] * a + under[2] * (1 - a),
        1.0,
    )


def ratio(ink: Colour, fill: Colour) -> float:
    """The contrast ratio of ``ink`` set on ``fill`` (WCAG 2): the lighter's relative luminance
    plus 0.05 over the darker's plus 0.05."""
    a, b = _luminance(_over(ink, fill)), _luminance(fill)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


# ── the rule ──────────────────────────────────────────────────────────────────────────────────

#: Per program: the hue token, its ink token, how many hues, and the two inks a view already has
#: (the ink 2.2 set inside a bar, the label ink) — the darker of which is its dark label ink.
PROGRAMS = {
    "lodestar": ("--viz-{n}", "--viz-{n}-contrast", 6, ("--accent-contrast", "--text-primary")),
    "polaris": ("--lane-{n}", "--lane-{n}-ink", 10, ("--panel", "--ink")),
}
#: The third candidate (G19), one token per view.
DARKEST = "--ink-darkest"


def is_light(view: str, chain: Sequence[Mapping[str, str]]) -> bool:
    """A LIGHT view: its slide's ground, seen over white, has a relative luminance over 0.5."""
    ground = _colour(_value(GROUND[view.split(":")[0]], chain))
    return _luminance(_over(ground, WHITE)) > 0.5


def candidates(view: str, chain: Sequence[Mapping[str, str]]) -> tuple[Colour, Colour, Colour]:
    """G19's three inks in a view: its dark label ink, white, and its darkest ink token."""
    _hue, _ink, _hues, (inside, label) = PROGRAMS[view.split(":")[0]]
    inks = [_colour(_value(inside, chain)), _colour(_value(label, chain))]
    dark = min(inks, key=lambda c: _luminance(_over(c, WHITE)))
    return dark, WHITE, _colour(_value(DARKEST, chain))


def verdicts(views: Mapping[str, list[dict[str, str]]]) -> list[tuple[str, int, str, float]]:
    """``(view, hue, problem, the best candidate's ratio)`` for every hue of every view whose ink
    token is NOT the highest-contrast ink of the three, or whose best candidate stays under
    4.5:1 — and ``(view, 0, problem, 0.0)`` for a view whose darkest ink is not what G19 reads
    (black in a light view; the dark label ink in a dark one). ``problem`` names which. ``[]``:
    every pair keeps the rule."""
    out = []
    for view, chain in views.items():
        hue_token, ink_token, hues, _inks = PROGRAMS[view.split(":")[0]]
        dark, white, darkest = candidates(view, chain)
        want = BLACK if is_light(view, chain) else dark
        if darkest != want:
            out.append((view, 0, f"its darkest ink is {darkest}, not {want}", 0.0))
        for n in range(1, hues + 1):
            fill = _colour(_value(hue_token.format(n=n), chain))
            got = _colour(_value(ink_token.format(n=n), chain))
            best = max(ratio(dark, fill), ratio(white, fill), ratio(darkest, fill))
            if abs(ratio(got, fill) - best) > 1e-9:
                out.append(
                    (view, n, f"its ink reads {ratio(got, fill):.2f}:1, not {best:.2f}", best)
                )
            elif best < AA:
                out.append((view, n, f"no candidate reaches 4.5:1 (best {best:.2f})", best))
    return out


def _all_views() -> dict[str, list[dict[str, str]]]:
    return {
        **lodestar_views((STATIC / "lodestar_tokens.css").read_text(encoding="utf-8")),
        **polaris_views((STATIC / "sf-themes.css").read_text(encoding="utf-8")),
    }


# ── the tests ─────────────────────────────────────────────────────────────────────────────────


def test_the_sheets_carry_an_ink_for_every_hue_of_every_view() -> None:
    """What the rule below stands on: five LODESTAR views (four and print) of six hues and four
    Polaris² themes of ten — 70 pairs, each ink a colour this test can read — and every view a
    darkest ink and a ground; the light ones are Bright, print and daylight."""
    views = _all_views()
    assert sorted(views) == sorted(
        [f"lodestar:{v}" for v in ("dark", "bright", "contrast", "console", "print")]
        + [f"polaris:{t}" for t in ("console", "daylight", "apollo", "jarvis")]
    )
    pairs = 0
    for view, chain in views.items():
        hue_token, ink_token, hues, _inks = PROGRAMS[view.split(":")[0]]
        _colour(_value(DARKEST, chain))
        for n in range(1, hues + 1):
            _colour(_value(hue_token.format(n=n), chain))
            _colour(_value(ink_token.format(n=n), chain))
            pairs += 1
    assert pairs == 5 * 6 + 4 * 10
    light = sorted(view for view, chain in views.items() if is_light(view, chain))
    assert light == ["lodestar:bright", "lodestar:print", "polaris:daylight"]


def test_every_text_inside_a_bar_takes_the_highest_contrast_ink() -> None:
    """G19 on every hue of every view: the ink token IS the highest-contrast ink of the three
    candidates and it reaches 4.5:1 — on all 70 pairs; a pair on which no candidate does is
    named by view and hue. (G9's two-ink rule left four pairs short; the darkest ink closes
    them — see the mutation twin below.)"""
    assert verdicts(_all_views()) == []


def test_the_inks_are_what_this_module_says_they_are() -> None:
    """The choice, pinned in words a reader can check against the sheets — by the token each ink
    is WRITTEN as: the dark views keep 2.2's dark ink on every hue; Bright (and print) set the
    darkest ink, black, on all six; daylight sets it on lanes 2, 5 and 6 (the orange, the amber
    G9 named and the teal) and white on the rest. The lowest ratio of each light view, two
    decimals."""
    views = _all_views()
    picked, lowest = {}, {}
    for view, chain in views.items():
        hue_token, ink_token, hues, (inside, label) = PROGRAMS[view.split(":")[0]]
        names = {
            f"var({inside})": "inside",
            f"var({label})": "label",
            "#FFFFFF": "white",
            f"var({DARKEST})": "darkest",
        }
        picked[view] = [
            names[next(b[ink_token.format(n=n)] for b in chain if ink_token.format(n=n) in b)]
            for n in range(1, hues + 1)
        ]
        lowest[view] = round(
            min(
                ratio(
                    _colour(_value(ink_token.format(n=n), chain)),
                    _colour(_value(hue_token.format(n=n), chain)),
                )
                for n in range(1, hues + 1)
            ),
            2,
        )
    assert picked["lodestar:dark"] == picked["lodestar:contrast"] == ["inside"] * 6
    assert picked["lodestar:console"] == ["inside"] * 6
    assert picked["lodestar:bright"] == picked["lodestar:print"] == ["darkest"] * 6
    assert all(picked[f"polaris:{t}"] == ["inside"] * 10 for t in ("console", "apollo", "jarvis"))
    black = {2, 5, 6}  # the orange, the amber and the teal
    assert picked["polaris:daylight"] == [
        "darkest" if n in black else "white" for n in range(1, 11)
    ]
    assert (lowest["lodestar:bright"], lowest["lodestar:print"]) == (4.85, 4.85)
    assert lowest["polaris:daylight"] == 4.78


@pytest.mark.parametrize(
    ("view", "token", "ink", "named"),
    [
        # 2.2's inside ink back in Bright (white on every hue): every hue is named — black wins all
        ("lodestar:bright", "--viz-{n}-contrast", "#FFFFFF", {1, 2, 3, 4, 5, 6}),
        # G9's dark ink in Bright (the label ink, #0C1420): black beats it on every hue
        ("lodestar:bright", "--viz-{n}-contrast", "var(--text-primary)", {1, 2, 3, 4, 5, 6}),
        # ... and in daylight (the slide's white ground on every lane): the three black lanes
        ("polaris:daylight", "--lane-{n}-ink", "#FFFFFF", {2, 5, 6}),
        # the LOWER ink everywhere in a dark view (white on Console's hues)
        ("lodestar:console", "--viz-{n}-contrast", "#FFFFFF", {1, 2, 3, 4, 5, 6}),
        # the label ink (light) set inside jarvis's bars
        ("polaris:jarvis", "--lane-{n}-ink", "var(--ink)", set(range(1, 11))),
    ],
)
def test_mutation_an_ink_that_is_not_the_highest_one_is_named(
    view: str, token: str, ink: str, named: set[int]
) -> None:
    """MUTATION (in memory): every ink token of one view pointed at the ink 2.2 used there, at
    G9's two-ink choice, or at the lower ink — the same check names exactly the hues it breaks,
    by view and number. (Renamed from ``..._not_the_higher_one_...`` with G19's third ink.)"""
    views = _all_views()
    hues = PROGRAMS[view.split(":")[0]][2]
    first = dict(views[view][0])
    first.update({token.format(n=n): ink for n in range(1, hues + 1)})
    views[view] = [first, *views[view][1:]]
    found = verdicts({view: views[view]})
    assert {n for _v, n, problem, _best in found if problem.startswith("its ink")} == named


@pytest.mark.parametrize(
    ("view", "short"),
    [
        # G9's two candidates: the darkest ink taken back to the dark label ink in the light views
        ("lodestar:bright", {5: 4.33}),
        ("lodestar:print", {5: 4.33}),
        ("polaris:daylight", {2: 4.33, 6: 4.15}),
    ],
)
def test_mutation_without_the_darkest_ink_the_short_pairs_are_named(
    view: str, short: dict[int, float]
) -> None:
    """MUTATION (in memory): a light view whose darkest ink is its dark label ink — G9's two
    candidates — with its ink tokens set as G9 chose them. The check names the view's darkest ink
    and, by view and hue, every pair on which no candidate then reaches 4.5:1: LODESTAR's green
    (Bright and print) and daylight's orange and teal — the four the lead's G19 closes."""
    views = _all_views()
    chain = views[view]
    hue_token, ink_token, hues, (_inside, label) = PROGRAMS[view.split(":")[0]]
    dark, white, _black = candidates(view, chain)
    first = dict(chain[0])
    first[DARKEST] = _value(label, chain)
    for n in range(1, hues + 1):
        fill = _colour(_value(hue_token.format(n=n), chain))
        g9 = label if ratio(dark, fill) > ratio(white, fill) else None
        first[ink_token.format(n=n)] = f"var({g9})" if g9 else "#FFFFFF"
    found = verdicts({view: [first, *chain[1:]]})
    assert [problem for _v, n, problem, _b in found if n == 0] == [
        f"its darkest ink is {dark}, not {BLACK}"
    ]
    assert {n: round(best, 2) for _v, n, problem, best in found if n} == short
    assert all("no candidate reaches 4.5:1" in p for _v, n, p, _b in found if n)


def test_mutation_a_dark_views_darkest_ink_set_to_black_is_named() -> None:
    """MUTATION (in memory): black as the darkest ink of a DARK view (Polaris² console) — G19's
    reading keeps a dark view's own near-black on its bars; the check names the view."""
    views = _all_views()
    chain = views["polaris:console"]
    first = {**chain[0], DARKEST: "#000000"}
    found = verdicts({"polaris:console": [first, *chain[1:]]})
    assert [(n, p.split(",")[0]) for _v, n, p, _b in found if n == 0] == [
        (0, "its darkest ink is (0.0")
    ]


# ── the finished part's tone (LODESTAR 2.5, CONTRACT D6 as PLAN-R amends it) ─────────────────
#
# Ruling 22 (the operator): the finished part of a bar is "a lighter shade of the bar's colour
# (darker for the dark colours in PowerPoint and PDF) plus a thin line where 'done' ends". The
# sheets carry the SHADE as one literal token per hue and view — ``--viz-N-done`` (LODESTAR) and
# ``--lane-N-done`` (Polaris²) — and the thin line (the done mark) is drawn in the bar's own
# inside ink, the token pinned above. THE TONE RULE (PLAN-R; D6's "35 % toward the theme's ink"
# is replaced — it left the inside ink at 2.83:1 on Bright's green): the hue mixed 35 % per
# channel toward a POLE — white when the inside ink, as seen on the bar, is darker than the bar,
# else black — each channel rounded half-up in integers, ``(13 * hue + 7 * pole + 10) // 20``.
# So the inside ink always moves AWAY from the bar's shade and keeps its contrast there too.

#: Per program: the token of hue N's done tone (``PROGRAMS``' tuples stay as they are).
DONE = {"lodestar": "--viz-{n}-done", "polaris": "--lane-{n}-done"}
#: A done tone is told apart from its bar by at least this ratio (WCAG 2's formula, hue : tone).
SEPARATION = 1.05
#: The done mark — a graphic, WCAG 2.1's 1.4.11 — is seen at 3:1 against the bar AND the tone.
MARK = 3.0


def done_tone(hue: Colour, ink: Colour) -> Colour:
    """THE TONE RULE, typed here: ``hue`` mixed 35 % toward white when its inside ``ink`` (as
    seen on the bar) is darker than the bar, else toward black — per channel, in integers,
    rounded half-up: ``(13 * hue + 7 * pole + 10) // 20``. A hue that is not opaque, or not
    whole numbers per channel, is refused (a literal tone of it would mean nothing)."""
    if hue[3] != 1.0 or any(c != int(c) for c in hue[:3]):
        raise ValueError(f"not an opaque hue of whole channels: {hue}")
    pole = 255 if _luminance(_over(ink, hue)) < _luminance(hue) else 0
    r, g, b = ((13 * int(c) + 7 * pole + 10) // 20 for c in hue[:3])
    return (float(r), float(g), float(b), 1.0)


def done_rows(
    views: Mapping[str, Sequence[Mapping[str, str]]],
) -> list[tuple[str, Colour, Colour, Colour]]:
    """``(view-hue, hue, inside ink, done tone)`` for every hue of every view, each resolved
    through the view's chain; the id is ``"<view>-<n>"`` (``lodestar:dark-1``)."""
    out = []
    for view, chain in views.items():
        program = view.split(":")[0]
        hue_token, ink_token, hues, _inks = PROGRAMS[program]
        for n in range(1, hues + 1):
            out.append(
                (
                    f"{view}-{n}",
                    _colour(_value(hue_token.format(n=n), chain)),
                    _colour(_value(ink_token.format(n=n), chain)),
                    _colour(_value(DONE[program].format(n=n), chain)),
                )
            )
    return out


def not_the_rule(views: Mapping[str, Sequence[Mapping[str, str]]]) -> set[str]:
    """The ids whose done tone is not THE TONE RULE over their resolved hue and ink."""
    return {pair for pair, hue, ink, tone in done_rows(views) if tone != done_tone(hue, ink)}


def short_inks(views: Mapping[str, Sequence[Mapping[str, str]]]) -> dict[str, float]:
    """The ids whose inside ink, set on the done tone, stays under 4.5:1 — with the ratio."""
    found = {pair: ratio(ink, tone) for pair, _hue, ink, tone in done_rows(views)}
    return {pair: r for pair, r in found.items() if r < AA}


def unseen_marks(views: Mapping[str, Sequence[Mapping[str, str]]]) -> dict[str, float]:
    """The ids whose done mark (the inside ink) is under 3:1 against its bar or its tone."""
    found = {
        pair: min(ratio(ink, hue), ratio(ink, tone)) for pair, hue, ink, tone in done_rows(views)
    }
    return {pair: r for pair, r in found.items() if r < MARK}


def darker_tones(views: Mapping[str, Sequence[Mapping[str, str]]]) -> set[str]:
    """The ids whose done tone is NOT lighter than its bar (relative luminance)."""
    return {
        pair for pair, hue, _ink, tone in done_rows(views) if _luminance(tone) <= _luminance(hue)
    }


def _per_view(values: Mapping[str, float]) -> dict[str, float]:
    """The lowest value of each view, from ``"<view>-<n>"`` ids."""
    out: dict[str, float] = {}
    for pair, value in values.items():
        view = pair.rsplit("-", 1)[0]
        out[view] = min(value, out.get(view, value))
    return out


def _replaced(css: str, block: str, token: str, value: str) -> str:
    """``css`` with the first literal declaration of ``token`` at or after ``block``'s opening
    set to ``value`` — an IN-MEMORY twin of one sheet, never a file on disk."""
    start = css.index(block)
    found = re.compile(re.escape(token) + r":\s*#[0-9A-F]{6};").search(css, start)
    if found is None:
        raise KeyError(f"{token} is not written as a literal after {block}")
    return css[: found.start()] + f"{token}: {value};" + css[found.end() :]


def _hex(c: Sequence[float]) -> str:
    """``#RRGGBB`` of a colour's first three channels."""
    return "#{:02X}{:02X}{:02X}".format(*(int(v) for v in c[:3]))


#: Every ``"<view>-<n>"`` id, from the views and hue counts alone (so it parametrises the rule's
#: test even on a sheet that carries no done token yet).
PAIRS = [
    f"{view}-{n}" for view in _all_views() for n in range(1, PROGRAMS[view.split(":")[0]][2] + 1)
]


def test_the_sheets_carry_a_done_tone_for_every_hue_of_every_view() -> None:
    """Every hue of every view — the 70 pairs — resolves its done token to a colour, WRITTEN as a
    literal ``#RRGGBB`` (uppercase; no ``var()``, no ``color-mix``) in the block that decides
    it, so the exports can carry the same value without a browser."""
    views = _all_views()
    assert len(done_rows(views)) == 5 * 6 + 4 * 10
    for view, chain in views.items():
        program = view.split(":")[0]
        for n in range(1, PROGRAMS[program][2] + 1):
            token = DONE[program].format(n=n)
            written = next(b[token] for b in chain if token in b)
            assert re.fullmatch(r"#[0-9A-F]{6}", written), (view, n, written)
    for sheet in ("lodestar_tokens.css", "sf-themes.css"):
        assert "color-mix" not in (STATIC / sheet).read_text(encoding="utf-8"), sheet


@pytest.mark.parametrize("pair", PAIRS)
def test_each_done_tone_is_the_rule_applied_to_its_hue_and_ink(pair: str) -> None:
    """THE TONE RULE on one hue of one view, the expected tone COMPUTED here from the resolved
    hue and inside ink. Four channels land exactly on a half where Python's ``round`` (half to
    even) and the rule's half-up part ways — ``lodestar:dark-1`` blue 223, ``lodestar:bright-3``
    and ``lodestar:print-3`` blue 249, ``polaris:apollo-7`` green 171 (``round``: 222 / 248 /
    248 / 170) — so a sheet built with ``round`` is red by name on exactly those four. (Two more
    halves, ``lodestar:contrast-3`` green 210 and ``polaris:daylight-10`` blue 46, round the
    same both ways.)"""
    view = pair.rsplit("-", 1)[0]
    rows = {p: (hue, ink, tone) for p, hue, ink, tone in done_rows({view: _all_views()[view]})}
    hue, ink, tone = rows[pair]
    assert _hex(tone) == _hex(done_tone(hue, ink)), (pair, _hex(hue), _hex(ink))
    assert pair not in not_the_rule({view: _all_views()[view]})


def test_mutation_d6s_mix_toward_the_label_ink_is_named() -> None:
    """MUTATION (in memory): CONTRACT D6's first rule — the hue 35 % toward the view's label ink
    (``--text-primary``) — written for Bright's green. The rule's check names exactly that pair,
    and the inside ink falls to 2.82:1 on it (2.83:1 before the channels are rounded to a
    literal): why D6's mix was replaced."""
    path = STATIC / "lodestar_tokens.css"
    css = path.read_text(encoding="utf-8")
    chain = lodestar_views(css)["lodestar:bright"]
    hue = _colour(_value("--viz-5", chain))
    label = _colour(_value("--text-primary", chain))
    d6 = _hex([round(0.65 * h + 0.35 * k) for h, k in zip(hue[:3], label[:3], strict=True)])
    views = {
        **lodestar_views(_replaced(css, '[data-theme="bright"]', "--viz-5-done", d6)),
        **polaris_views((STATIC / "sf-themes.css").read_text(encoding="utf-8")),
    }
    assert not_the_rule(views) == {"lodestar:bright-5"}
    assert {p: round(r, 2) for p, r in short_inks(views).items()} == {"lodestar:bright-5": 2.82}


def test_every_text_inside_a_bar_reaches_4_5_to_1_on_its_done_tone_too() -> None:
    """A text inside a bar crosses the finished part: its ink (the bar's own inside ink, G19)
    reaches 4.5:1 on the done tone as well as on the bar, on every hue of every view."""
    views = _all_views()
    lowest = _per_view({pair: ratio(ink, tone) for pair, _h, ink, tone in done_rows(views)})
    print("min inside-ink : done-tone per view", {v: round(r, 2) for v, r in lowest.items()})
    assert short_inks(views) == {}


def test_the_done_tone_is_told_apart_from_its_bar() -> None:
    """The done tone differs from its bar by at least 1.05:1 (WCAG 2's ratio, hue : tone) on
    every hue of every view. A 3:1 floor is NOT reachable together with the inside ink's 4.5:1
    — of the 70 pairs only 24 could hold both at any 1 % mix toward white or black (D2t's probe,
    2026-12-06) — which is why the operator's thin line (the done mark, the test below) marks
    where "done" ends: the shade is a hint, the line is the reading."""
    views = _all_views()
    found = {pair: ratio(hue, tone) for pair, hue, _ink, tone in done_rows(views)}
    print(
        "min bar : done-tone separation per view",
        {v: round(r, 3) for v, r in _per_view(found).items()},
    )
    assert {pair: r for pair, r in found.items() if r < SEPARATION} == {}


def test_mutation_a_done_tone_equal_to_its_bar_is_named() -> None:
    """MUTATION (in memory): Polaris² console's lane 4 done tone set to the lane's own hue — the
    separation check names exactly that pair."""
    css = (STATIC / "sf-themes.css").read_text(encoding="utf-8")
    hue = _value("--lane-4", polaris_views(css)["polaris:console"])
    views = polaris_views(_replaced(css, "html[data-theme=console]", "--lane-4-done", hue.upper()))
    found = {pair: ratio(h, t) for pair, h, _ink, t in done_rows(views)}
    assert {pair for pair, r in found.items() if r < SEPARATION} == {"polaris:console-4"}


def test_the_done_mark_is_seen_against_its_bar_and_its_tone() -> None:
    """The done mark is drawn in the hue's inside-ink token, so it is seen against the bar it
    ends AND the tone it closes: at least 3:1 to both (WCAG 2.1 1.4.11, a graphic) on every hue
    of every view."""
    views = _all_views()
    found = {
        pair: min(ratio(ink, hue), ratio(ink, tone)) for pair, hue, ink, tone in done_rows(views)
    }
    print("min done-mark contrast per view", {v: round(r, 2) for v, r in _per_view(found).items()})
    assert unseen_marks(views) == {}


def test_mutation_a_done_tone_equal_to_its_ink_is_named() -> None:
    """MUTATION (in memory): LODESTAR Dark's hue 2 done tone pointed at its own inside ink — the
    mark vanishes on the tone; the check names exactly that pair."""
    css = (STATIC / "lodestar_tokens.css").read_text(encoding="utf-8")
    start = css.index(":root {")
    found = re.compile(r"--viz-2-done:\s*#[0-9A-F]{6};").search(css, start)
    assert found is not None
    twin = css[: found.start()] + "--viz-2-done: var(--viz-2-contrast);" + css[found.end() :]
    assert set(unseen_marks(lodestar_views(twin))) == {"lodestar:dark-2"}


DARKER_IN_DAYLIGHT = {f"polaris:daylight-{n}" for n in (1, 3, 4, 7, 8, 9, 10)}


def test_which_done_tones_are_lighter_than_their_bar() -> None:
    """A PIN of PLAN-R's L-14 (R-attack RA-02), not a rule: ruling 22 asks for "a lighter shade
    of the bar's colour", and THE TONE RULE gives one on every LODESTAR view and on three of
    Polaris²'s four themes — but on daylight's seven lanes whose inside ink is WHITE (1, 3, 4,
    7, 8, 9, 10) the tone moves away from white, so it is DARKER than the bar; a lighter shade
    there would leave the white text under 4.5:1. The operator was asked (PLAN-R question 3) and
    chose the darker shade (2026-12-06, "Darker shade (Recommended)"). If that choice changes —
    (b) a lighter shade with black ink over the done part, or (c) the least whitening that keeps
    white at 4.5:1 — THIS pin moves, by name, with the sheet."""
    views = _all_views()
    darker = darker_tones(views)
    census = {
        view: sorted(int(p.rsplit("-", 1)[1]) for p in darker if p.rsplit("-", 1)[0] == view)
        for view in views
    }
    print("darker done tones per view", census)
    assert darker == DARKER_IN_DAYLIGHT


def test_mutation_daylights_lane_1_toward_white_is_named() -> None:
    """MUTATION (in memory): daylight's lane 1 tone recomputed with the pole WHITE (the lighter
    shade ruling 22's words ask for) — the census loses exactly that pair, and its white ink
    falls under 4.5:1 there."""
    css = (STATIC / "sf-themes.css").read_text(encoding="utf-8")
    hue = _colour(_value("--lane-1", polaris_views(css)["polaris:daylight"]))
    white = _hex([(13 * int(c) + 7 * 255 + 10) // 20 for c in hue[:3]])
    views = polaris_views(_replaced(css, "html[data-theme=daylight]", "--lane-1-done", white))
    assert darker_tones(views) == DARKER_IN_DAYLIGHT - {"polaris:daylight-1"}
    assert set(short_inks(views)) == {"polaris:daylight-1"}
