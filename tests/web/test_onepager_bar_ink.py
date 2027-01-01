"""Flags G9 and G19 (LODESTAR 2.4): a text INSIDE a One-Pager bar is set in that bar's CONTRAST ink.

The operator asked for a bar's start date "in a contrasting font color to the bar so that it is
easily visible" (2026-12-01); the build contract's flag G9 makes it a rule for EVERY text inside a
bar — a date run or the item's name — in every painter, and G19 (2026-12-02) gives it THREE
candidates: the view's dark label ink, white, and the view's DARKEST ink (``--ink-darkest``:
``#000000`` where the view is light). The rule, one for all five painters: of the three, the ink
with the HIGHEST WCAG 2 contrast ratio against the bar's fill; it must reach 4.5:1, and a hue and
view on which no candidate does FAILS here, by view and hue — never accepted silently. (With two
candidates two hues of the swimlane palette fell short in a light view, the orange and the teal —
the exports' own hues — and the green of the six.)

RE-AIMED (ADR-0612): Polaris²'s two One-Pager pages are Marco's and load HIS sheet, so the swimlane
hues are read where they are painted from (``lodestar_tokens.css``: ``--lane-N`` and
``--lane-N-contrast``, in the four views and print), no longer from ``sf-themes.css``, whose
``--lane-N-ink`` no served page sets.

"The view's dark label ink" is the darker of two inks each view already has: the ink 2.2 set
inside a bar (``--accent-contrast``) and its label ink (``--text-primary``). In the dark views that
is 2.2's own inside ink; where 2.2 set white inside a bar (the Bright view and its print) it is the
label ink — exactly as the exports' print table pairs their label ink with white. "The view's
darkest ink" is black in a LIGHT view (its ground's relative luminance over one half: Bright, print)
and, in a DARK one, its dark label ink itself (the lead's flag reads "#000000 where the view is
light"; a dark view's darkest text ink — LODESTAR's ``--text-inverse`` — IS that ink), so black
never replaces the near-black a dark view already sets on its bars.

The browser painter does not compute an ink: it sets ``--bar-ink`` on an item's group to the token
of its hue — ``--lane-N-contrast`` — and the sheet sets every inside text in it. This module reads
those tokens from the sheet the browsers load and recomputes every pair; the arithmetic (relative
luminance, ``(L1 + 0.05) / (L2 + 0.05)``) is typed here from WCAG 2, not imported. That the painter
USES the tokens is measured in the browser (the contrast sweep of
``tests/lodestar/test_lodestar_studio_browser.py``).
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.web.app import SessionState, create_app

STATIC = Path(__file__).resolve().parents[2] / "src" / "schedule_forensics" / "web" / "static"

Colour = tuple[float, float, float, float]
WHITE: Colour = (255.0, 255.0, 255.0, 1.0)
AA = 4.5

BLACK: Colour = (0.0, 0.0, 0.0, 1.0)
#: The ground a slide is painted on: what makes a view LIGHT (G19's darkest ink is black there) or
#: dark.
GROUND = "--bg-panel"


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

#: Per palette — the six hues of the sheet, and the ten swimlane hues the slide's bars are painted
#: in: the hue token, its ink token, how many hues, and the two inks a view already has (the ink 2.2
#: set inside a bar, the label ink) — the darker of which is its dark label ink.
PROGRAMS = {
    "lodestar": ("--viz-{n}", "--viz-{n}-contrast", 6, ("--accent-contrast", "--text-primary")),
    "lanes": ("--lane-{n}", "--lane-{n}-contrast", 10, ("--accent-contrast", "--text-primary")),
}
#: The third candidate (G19), one token per view.
DARKEST = "--ink-darkest"


def is_light(view: str, chain: Sequence[Mapping[str, str]]) -> bool:
    """A LIGHT view: its slide's ground, seen over white, has a relative luminance over 0.5."""
    ground = _colour(_value(GROUND, chain))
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
    views = lodestar_views((STATIC / "lodestar_tokens.css").read_text(encoding="utf-8"))
    return {**views, **{f"lanes:{view.split(':')[1]}": chain for view, chain in views.items()}}


# ── the tests ─────────────────────────────────────────────────────────────────────────────────


def test_the_two_pages_load_the_sheet_these_inks_are_read_from() -> None:
    """Polaris²'s One-Pager pages take their colours from the sheet this module reads, and not from
    the themes of the other pages."""
    client = TestClient(create_app(SessionState()))
    for path in ("/onepager", "/onepager-compare"):
        sheets = re.findall(r'<link rel=stylesheet href="/static/([\w.-]+)', client.get(path).text)
        assert sheets == ["lodestar_tokens.css", "lodestar_studio.css"], path
    served = client.get("/static/lodestar_tokens.css").text
    assert served == (STATIC / "lodestar_tokens.css").read_text(encoding="utf-8")


def test_the_sheets_carry_an_ink_for_every_hue_of_every_view() -> None:
    """What the rule below stands on: five views (four and print), each of six hues and of ten
    swimlane hues — 80 pairs, each ink a colour this test can read — and every view a darkest ink
    and a ground; the light ones are Bright and print."""
    views = _all_views()
    assert sorted(views) == sorted(
        f"{palette}:{v}"
        for palette in ("lodestar", "lanes")
        for v in ("dark", "bright", "contrast", "console", "print")
    )
    pairs = 0
    for view, chain in views.items():
        hue_token, ink_token, hues, _inks = PROGRAMS[view.split(":")[0]]
        _colour(_value(DARKEST, chain))
        for n in range(1, hues + 1):
            _colour(_value(hue_token.format(n=n), chain))
            _colour(_value(ink_token.format(n=n), chain))
            pairs += 1
    assert pairs == 5 * 6 + 5 * 10
    light = sorted(view for view, chain in views.items() if is_light(view, chain))
    assert light == ["lanes:bright", "lanes:print", "lodestar:bright", "lodestar:print"]


def test_every_text_inside_a_bar_takes_the_highest_contrast_ink() -> None:
    """G19 on every hue of every view: the ink token IS the highest-contrast ink of the three
    candidates and it reaches 4.5:1 — on all 80 pairs; a pair on which no candidate does is
    named by view and hue. (G9's two-ink rule left pairs short; the darkest ink closes them — see
    the mutation twin below.)"""
    assert verdicts(_all_views()) == []


def test_the_inks_are_what_this_module_says_they_are() -> None:
    """The choice, pinned in words a reader can check against the sheets — by the token each ink
    is WRITTEN as. Of the six hues the dark views keep 2.2's dark ink on every one, and Bright (and
    print) set the darkest ink, black, on all six. Of the ten swimlane hues every view sets white
    but on lanes 2, 5 and 6 (the orange, the amber G9 named and the teal): there 2.2's dark ink in
    a dark view and black in a light one. The lowest ratio of each, two decimals."""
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
    dark_on = {2, 5, 6}  # the orange, the amber and the teal
    for view in ("dark", "bright", "contrast", "console", "print"):
        dark = "darkest" if view in ("bright", "print") else "inside"
        assert picked[f"lanes:{view}"] == [
            dark if n in dark_on else "white" for n in range(1, 11)
        ], view
    assert (lowest["lodestar:bright"], lowest["lodestar:print"]) == (4.85, 4.85)
    assert {v.split(":")[1]: low for v, low in lowest.items() if v.startswith("lanes:")} == {
        "dark": 4.55,
        "bright": 4.78,
        "contrast": 4.78,
        "console": 4.53,
        "print": 4.78,
    }


@pytest.mark.parametrize(
    ("view", "token", "ink", "named"),
    [
        # 2.2's inside ink back in Bright (white on every hue): every hue is named — black wins all
        ("lodestar:bright", "--viz-{n}-contrast", "#FFFFFF", {1, 2, 3, 4, 5, 6}),
        # G9's dark ink in Bright (the label ink, #0C1420): black beats it on every hue
        ("lodestar:bright", "--viz-{n}-contrast", "var(--text-primary)", {1, 2, 3, 4, 5, 6}),
        # ... and white on every swimlane: the three black lanes
        ("lanes:bright", "--lane-{n}-contrast", "#FFFFFF", {2, 5, 6}),
        ("lanes:dark", "--lane-{n}-contrast", "#FFFFFF", {2, 5, 6}),
        # the LOWER ink everywhere in a dark view (white on Console's hues)
        ("lodestar:console", "--viz-{n}-contrast", "#FFFFFF", {1, 2, 3, 4, 5, 6}),
        # the label ink (light, and under white) set inside a dark view's bars
        ("lanes:console", "--lane-{n}-contrast", "var(--text-primary)", set(range(1, 11))),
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
        ("lanes:bright", {2: 4.33, 6: 4.45}),
        ("lanes:print", {2: 4.33, 6: 4.45}),
    ],
)
def test_mutation_without_the_darkest_ink_the_short_pairs_are_named(
    view: str, short: dict[int, float]
) -> None:
    """MUTATION (in memory): a light view whose darkest ink is its dark label ink — G9's two
    candidates — with its ink tokens set as G9 chose them. The check names the view's darkest ink
    and, by view and hue, every pair on which no candidate then reaches 4.5:1: the green of the
    six hues and the orange and the teal of the ten, in Bright and in print — what the lead's G19
    closes."""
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
    """MUTATION (in memory): black as the darkest ink of a DARK view (Console) — G19's
    reading keeps a dark view's own near-black on its bars; the check names the view."""
    views = _all_views()
    chain = views["lanes:console"]
    first = {**chain[0], DARKEST: "#000000"}
    found = verdicts({"lanes:console": [first, *chain[1:]]})
    assert [(n, p.split(",")[0]) for _v, n, p, _b in found if n == 0] == [
        (0, "its darkest ink is (0.0")
    ]


# ── the finished part (LODESTAR 2.10, R-A196-1 and 5) ─────────────────────────────────────────
#
# lead note: THE TONE RULE of LODESTAR 2.5 (ruling 22: the finished part a shade of the bar's own
# colour, ``--viz-N-done`` and ``--lane-N-done``) ended with the operator's test 1 of 2.10: "I want
# when I tell it to show % complete to be uniformly shown the same way in all swimlanes in the same
# color". Its fourteen tests (70 pairs of one rule, the inside ink at 4.5:1 on the tone, the tone
# 1.05:1 from its bar, the mark at 3:1 against both, their mutants) are replaced by
# ``tests/lodestar/test_lodestar_lane_tokens.py``, which holds the ONE colour in the four views and
# in print against all ten swimlane colours, each floor as high or higher: the part 2.5:1 from
# every bar (WAS 1.05), the mark 3:1 against both, a letter over the part 4.5:1. What stands here is
# that the old tones are gone: a token nobody paints is a second truth. (That Polaris²'s two pages
# paint no finished part at all stood here too; since ADR-0612 they read schedules, and do.)

#: The done mark, a graphic (WCAG 2.1 1.4.11), is seen at 3:1 against the bar AND the part.
MARK = 3.0
#: A tone of one hue, by either of its two old names.
TONE = re.compile(r"--(?:viz|lane)-(?:\d+|\{n\}|N|[\"'] ?\+[^;]{0,40}?)-done")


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


def tones_of_a_hue(texts: Mapping[str, str]) -> dict[str, list[str]]:
    """The files that name a finished tone of one hue, and the names."""
    return {name: found for name, text in texts.items() if (found := TONE.findall(text))}


def _program_text() -> dict[str, str]:
    root = STATIC.parents[1]
    return {
        str(path.relative_to(root)): path.read_text(encoding="utf-8")
        for kind in ("*.css", "*.js", "*.py")
        for path in root.rglob(kind)
    }


def test_no_sheet_and_no_painter_names_a_finished_tone_of_one_hue() -> None:
    texts = _program_text()
    assert {"web/static/sf-themes.css", "web/static/lodestar_slide.js"} <= set(texts)
    assert tones_of_a_hue(texts) == {}


def test_mutation_a_tone_that_comes_back_is_named() -> None:
    """MUTATION (in memory): each way the old tones were written, back in its file."""
    for name, line in (
        ("web/static/sf-themes.css", "--lane-4-done:#CEB1F0;"),
        ("web/static/lodestar_tokens.css", "--viz-2-done: #FFDD95;"),
        ("web/static/lodestar_slide.js", 'fill: "var(--lane-" + hue + "-done)"'),
    ):
        texts = _program_text()
        texts[name] += line
        assert list(tones_of_a_hue(texts)) == [name], line
