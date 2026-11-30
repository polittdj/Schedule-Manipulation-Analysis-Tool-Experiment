"""How wide a painter draws a string — committed advance tables for the One-Pager's faces.

The layouts used to size every string as ``characters x size x 0.52`` (:data:`~.onepager.CHAR_W`).
Measured in Chromium on LODESTAR's slide (ADR-0545's plan attack, 2026-11-30) that factor is not
a bound: a swimlane name set in IBM Plex Sans 600 runs 0.34 to 0.81 em per character (all-caps
0.59 to 0.67), an item label in IBM Plex Sans 400 0.40 to 0.57. A name the model called 84 pt
painted 96.9 pt, past its column and into the chart. This module replaces the factor with what
the faces actually are.

WHAT IS HERE
    One advance per KEY, in 1/1000 em, for the three proportional faces LODESTAR's slide sets
    text in — ``sans-400`` (IBM Plex Sans 400: item labels, legend), ``sans-600`` (IBM Plex Sans
    600: swimlane names) and ``display-600`` (Space Grotesk 600: the title) — plus, per face, the
    ordered key pairs the face's own kerning WIDENS and by how much. ``mono`` (IBM Plex Mono, any
    weight) is 600 for every glyph: the face is monospaced, measured 0.6000 em in Chromium
    (:data:`~.onepager.MONO_CHAR_W`). The two PDF faces are answered by the Adobe AFM tables
    :mod:`~schedule_forensics.reports.pdf` already carries — reused, never copied.

THE KEY SET (:data:`KEYS`, 105 characters — small on purpose, so a browser can measure all of it)
    The 95 printable ASCII characters U+0020..U+007E, then the ten typographic characters the
    layouts themselves write or an operator's paste from Word brings: no-break space, middle
    dot, en dash, em dash, the two single and the two double curly quotes, the ellipsis and the
    minus sign (:data:`EXTRA_KEYS`). Any OTHER character is charged :data:`UNKNOWN_UNITS` — the
    widest any glyph of the vendored face can paint (below) — so an accented letter is
    over-charged, never under-charged.

WHAT :func:`text_width` PROMISES
    An UPPER BOUND on the advance Chromium gives the string in that face: the sum of the glyph
    advances plus every widening pair. Kerning that TIGHTENS a pair (far more common: ``To``,
    ``AV``, ``P.``) and ligatures (``fi``) are ignored, so the result is never under and is
    exact for a string with neither. That is the property a layout needs: what it reserves, the
    painter fits in.

WHERE THE NUMBERS CAME FROM (2026-11-30; re-derive the same way, never by hand)
    The vendored WOFF2 files under ``web/static/fonts`` (``ibm-plex-sans-latin-400-normal``,
    ``-600-normal``, ``space-grotesk-latin-600-normal``; 1000 units per em each), read in a
    scratch environment with fontTools 4.69.1 and uharfbuzz (neither is, or may become, a
    dependency of this project)::

        font = TTFont(path); cmap = font.getBestCmap(); hmtx = font["hmtx"]
        advance = [hmtx[cmap[ord(k)]][0] for k in KEYS]
        # shaped(s): the sum of HarfBuzz's x_advance over the shaped buffer of s
        widening = {a + b: d for a in KEYS for b in KEYS
                    if (d := shaped(a + b) - shaped(a) - shaped(b)) > 0}

    Checked three ways before it was committed. (1) HarfBuzz, exhaustively: for all 1,157,625
    ordered triples of keys in each face, and 100,000 random strings of 4 to 24 keys, the shaped
    advance never exceeds this module's bound — contextual kerning and ligatures included.
    (2) Chromium 158.0.8127.36 (the headless shell the browser tests use), painting SVG
    ``<text>`` at 100 px with the vendored files loaded: each of the 105 keys of each face agreed
    with the table to 0.00013 em; of the 11,025 ordered pairs of each face, every widening pair
    measured exactly the table's amount (437, 434 and 40 pairs) and no other pair was widened;
    3,000 random strings of 3 to 40 keys never exceeded the bound; IBM Plex Mono at 400, 600
    and 700 measured 600 on every key.
    (3) :data:`UNKNOWN_UNITS` is, per face, the most ANY glyph of the vendored file can paint:
    its advance plus the most its two neighbours' kerning can add — U+0152 between widening
    neighbours for the two sans faces (985 + 30, 994 + 30), ``@`` (1017) for the display face.

WHAT IT DOES NOT KNOW (UNVERIFIED — say so wherever a width is load-bearing)
    A character NO vendored face carries is drawn by whatever fallback face the machine has,
    and no table can bound that. Measured in this build container only: in the sans stack the
    arrows U+2190 / U+2192 are 0.954 em (under the charge) but U+25B2 is 1.011 and an emoji
    1.248 (over it); in the mono stack the arrows are 0.602 em, a CJK glyph 1.0 — against the
    flat 0.6 charged. Calibri (the .pptx and the Polaris² pages) has no table here. The plan
    attack's own measurement, not repeated for this module: its metric twin set bold averaged
    0.474 em a character over twenty swimlane names against 0.531 for IBM Plex Sans 600, but
    ran wider on one of them (0.816 against 0.812) — evidence that it is usually the narrower
    face, not a bound.
"""

from __future__ import annotations

from collections.abc import Iterable

#: The faces :func:`text_width` answers for. The first three are the committed tables.
SANS_400 = "sans-400"
SANS_600 = "sans-600"
DISPLAY_600 = "display-600"
MONO = "mono"
HELVETICA = "helvetica"
HELVETICA_BOLD = "helvetica-bold"
TABLE_FACES: tuple[str, ...] = (SANS_400, SANS_600, DISPLAY_600)
FACES: tuple[str, ...] = (*TABLE_FACES, MONO, HELVETICA, HELVETICA_BOLD)

#: The ten keys past ASCII, in table order: no-break space, middle dot, en dash, em dash, left
#: and right single quote, left and right double quote, ellipsis, minus sign.
EXTRA_KEYS = "\u00a0\u00b7\u2013\u2014\u2018\u2019\u201c\u201d\u2026\u2212"
#: Every character a table carries, in table order: U+0020..U+007E, then :data:`EXTRA_KEYS`.
KEYS = "".join(chr(c) for c in range(0x20, 0x7F)) + EXTRA_KEYS

UNITS_PER_EM = 1000
#: IBM Plex Mono: every glyph, every weight.
MONO_UNITS = 600
#: What a character outside :data:`KEYS` is charged, per table face — the most any glyph of the
#: vendored file can paint (see the module docstring).
UNKNOWN_UNITS: dict[str, int] = {SANS_400: 1015, SANS_600: 1024, DISPLAY_600: 1017}

# fmt: off
_SANS_400: tuple[int, ...] = (
    # 0x20..0x2F   space ! " # $ % & ' ( ) * + , - . /
    236, 284, 419, 713, 598, 927, 694, 242, 335, 335, 450, 600, 272, 399, 272, 383,
    # 0x30..0x3F   0-9 : ; < = > ?
    600, 600, 600, 600, 600, 600, 600, 600, 600, 600, 292, 292, 600, 600, 600, 477,
    # 0x40..0x4F   @ A-O
    891, 641, 653, 621, 671, 583, 559, 695, 707, 400, 510, 634, 501, 812, 707, 708,
    # 0x50..0x5F   P-Z [ \ ] ^ _
    606, 708, 640, 581, 572, 678, 609, 891, 613, 593, 580, 317, 383, 317, 600, 565,
    # 0x60..0x6F   ` a-o
    600, 534, 580, 503, 580, 549, 324, 528, 568, 250, 250, 527, 272, 873, 568, 560,
    # 0x70..0x7E   p-z { | } ~
    580, 580, 367, 487, 351, 568, 492, 768, 507, 499, 464, 343, 314, 343, 600,
    # the ten typographic keys, in EXTRA_KEYS order: nbsp, middle dot, en dash, em dash,
    # the two single curly quotes, the two double curly quotes, ellipsis, minus
    236, 326, 588, 780, 273, 273, 475, 474, 803, 600,
)
_SANS_600: tuple[int, ...] = (
    # 0x20..0x2F   space ! " # $ % & ' ( ) * + , - . /
    236, 309, 471, 656, 600, 960, 713, 260, 337, 337, 556, 600, 299, 402, 299, 437,
    # 0x30..0x3F   0-9 : ; < = > ?
    600, 600, 600, 600, 600, 600, 600, 600, 600, 600, 319, 319, 600, 600, 600, 493,
    # 0x40..0x4F   @ A-O
    899, 672, 663, 642, 689, 600, 577, 712, 719, 423, 545, 678, 521, 817, 719, 712,
    # 0x50..0x5F   P-Z [ \ ] ^ _
    641, 712, 664, 611, 580, 689, 638, 949, 655, 632, 599, 329, 437, 329, 600, 559,
    # 0x60..0x6F   ` a-o
    600, 559, 600, 513, 600, 558, 350, 545, 588, 275, 275, 562, 294, 888, 588, 563,
    # 0x70..0x7E   p-z { | } ~
    600, 600, 393, 499, 374, 588, 524, 819, 544, 524, 502, 363, 376, 363, 600,
    # the ten typographic keys, in EXTRA_KEYS order: nbsp, middle dot, en dash, em dash,
    # the two single curly quotes, the two double curly quotes, ellipsis, minus
    236, 349, 588, 780, 292, 292, 517, 517, 869, 600,
)
_DISPLAY_600: tuple[int, ...] = (
    # 0x20..0x2F   space ! " # $ % & ' ( ) * + , - . /
    255, 287, 492, 634, 608, 761, 594, 284, 393, 387, 535, 620, 284, 438, 287, 384,
    # 0x30..0x3F   0-9 : ; < = > ?
    646, 444, 596, 607, 633, 600, 617, 556, 606, 617, 287, 287, 620, 620, 620, 579,
    # 0x40..0x4F   @ A-O
    1017, 633, 663, 643, 665, 556, 535, 661, 656, 259, 606, 622, 543, 878, 668, 674,
    # 0x50..0x5F   P-Z [ \ ] ^ _
    603, 674, 632, 608, 588, 671, 618, 892, 642, 621, 576, 352, 384, 352, 620, 620,
    # 0x60..0x6F   ` a-o
    292, 577, 639, 589, 639, 581, 437, 639, 615, 261, 263, 558, 261, 855, 615, 613,
    # 0x70..0x7E   p-z { | } ~
    639, 639, 391, 525, 457, 615, 546, 788, 592, 615, 519, 458, 253, 458, 620,
    # the ten typographic keys, in EXTRA_KEYS order: nbsp, middle dot, en dash, em dash,
    # the two single curly quotes, the two double curly quotes, ellipsis, minus
    255, 210, 590, 894, 284, 284, 492, 492, 769, 620,
)
_WIDEN_SANS_400: tuple[tuple[str, str, int], ...] = (
    ("r", "\u2019\u201d", 55), ("(_", "j", 50), ("g", "_", 50), ("r", "\u2018\u201c", 50),
    ("f", "\u2018\u2019\u201c\u201d", 40), ("vwy", "\u2019\u201d", 40), ("f", "T", 35),
    ("v", "\u2018\u201c", 35), (",.\u2026", "Z", 30), ("/", "T", 30),
    ("?", "\u2018\u2019\u201c\u201d", 30), ("L", "_", 30), ("W", "?", 30),
    ("Y", "\u2019\u201d", 30), ("Z", ",.\u2026", 30), ("f", "\"'*?", 30), ("r", "\"'*", 30),
    ("y", "\u2018\u201c", 30), ("L", ",./\u2026", 25), ("V", "\u2019\u201d", 25), ("_", "Z", 25),
    ("fg", ")", 25), ("\u2019\u201d", "W", 25), ("T", "T", 23), ("\"'*", "vwy", 20),
    ("(\u2018\u201c", "TVWY", 20), ("/", "VWY", 20), ("PW", "\u2018\u2019\u201c\u201d", 20),
    ("T", ")\u2018\u2019\u201c\u201d", 20), ("VY", ")\u2018\u201c", 20), ("X", "_", 20),
    ("_", "Xgx", 20), ("a", "/", 20), ("f", "!W", 20), ("g", "/\u2018\u2019\u201c\u201d", 20),
    ("t", "]}\u2019\u201d", 20), ("vwy", "\"'*", 20), ("x", "_\u2019\u201d", 20),
    ("z", "\u2019\u201d", 20), ("\u2019\u201d", "TVY", 20), ("L", "A", 19), ("L", "z", 16),
    ("l", "Z", 16), ("\"'*", "TW", 15), (",.\u2026", "Az", 15), ("-\u2013\u2014", "CGOQ", 15),
    ("?r", "W", 15), ("A", ",.A_\u2026", 15), ("DOQ", "-\u2013\u2014", 15), ("F", ")?", 15),
    ("T", "\"'*W", 15), ("VY", "?", 15), ("W", "\"'*T", 15), ("Zl", "_", 15), ("_g", "A", 15),
    ("f", "CGOQ]}", 15), ("k", "A\u2019\u201d", 15), ("w", "\u2018\u201c", 15),
    ("z", ",.\u2026", 15), ("\u2018\u201c", "v", 15), ("f", "Y", 14), ("l", "X", 14),
    ("\u2018\u201c", "t", 14), ("g", ",.\u2026", 13), ("k", "Z", 13), ("f", "V", 12),
    ("g", "j", 11), ("\"'*", "VYxz", 10), ("&-\u2013\u2014", "cdeoq", 10), ("(", "Xgy", 10),
    (",.\u2026", "X", 10), ("?", "V", 10), ("A", "z", 10),
    ("C", "\"'*\u2018\u2019\u201c\u201d", 10), ("GSbeop", "-\u2013\u2014", 10), ("Ikt", "_", 10),
    ("K", "),.z\u2026", 10), ("L", "x", 10), ("VYx", "\"'*", 10), ("W", ")", 10),
    ("X", ",.?z\u2026", 10), ("Z", ")\u2018\u2019\u201c\u201d", 10), ("[{", "j", 10),
    ("_", "Ipz", 10), ("a", ",._\u2026", 10), ("c", "/\u2019\u201d", 10), ("f", "vy", 10),
    ("g\u2019\u201d", "Z", 10), ("jqu", "\u2019\u201d", 10), ("l", ",.A\u2026", 10),
    ("r", "CGOQvy", 10), ("z", "\"'*AX_\u2018\u201c", 10), ("\u2018\u201c", "fy", 10),
    ("ac", "A", 8), ("f", "X", 8), ("r", "S", 7), ("ac", "Z", 6), ("t", "A", 6),
    ("\"'*\u2018\u201c", "Z", 5), (",.\u2026", "a", 5), ("A", "JX", 5), ("C", "W", 5),
    ("Ex", "\u2018\u201c", 5), ("F", "\"'*\u2018\u2019\u201c\u201d", 5), ("P", "\"'*Ww", 5),
    ("T", "VY", 5), ("Ur", "w", 5), ("V", "TVWY", 5), ("W", "VWY", 5), ("X", "A\u2019\u201d", 5),
    ("Y", "TVW", 5), ("Z", "\"'*", 5), ("c", "J\u2018\u201c", 5), ("g", "\"'*CGOQX]y}", 5),
    ("g", "w", 4), ("r", "ft", 4), ("A", "a", 3), ("S", "W", 3), ("c", "S", 3), ("v", "t", 3),
    ("y", "f", 3), ("f", "Z", 2), ("g", "g", 2),
)
_WIDEN_SANS_600: tuple[tuple[str, str, int], ...] = (
    ("(", "j", 64), ("_", "j", 54), ("g", "_", 54), ("r", "\u2019\u201d", 34),
    ("f", "\u2018\u2019\u201c\u201d", 33), (",.\u2026", "Z", 30), ("Z", ",.\u2026", 30),
    ("f", "\"'*?", 30), ("r", "\"'*", 30), ("vy", "\u2019\u201d", 29), ("f", "TV", 28),
    ("g", ")", 26), ("w", "\u2019\u201d", 26), ("y", "\u2018\u201c", 26), ("_", "Z", 25),
    ("f", ")Y", 25), ("r", "\u2018\u201c", 25), ("\"'*", "v", 24), ("_", "g", 24), ("f", "W", 24),
    ("v", "\"'*\u2018\u201c", 24), ("/", "T", 23), ("L", "_", 23), ("g", "j", 23), ("g", "/A", 22),
    ("l", "_", 22), ("L", ",.\u2026", 21), ("\"'*", "wy", 20), ("(", "TVWY", 20), ("TVY", ")", 20),
    ("Xx", "_", 20), ("_", "Xx", 20), ("a", "/", 20), ("f", "!", 20), ("l", "A", 20),
    ("wy", "\"'*", 20), (",.\u2026", "A", 19), ("A", ",.\u2026", 19), ("L", "A", 18),
    ("T", "T", 17), ("kt", "_", 17), ("?", "\u2018\u2019\u201c\u201d", 16), ("\"'*", "TW", 15),
    ("-\u2013\u2014", "CGOQ", 15), ("?", "W", 15), ("AZ", "_", 15), ("DOQ", "-\u2013\u2014", 15),
    ("F", ")", 15), ("TW", "\"'*", 15), ("V", "?", 15), ("_", "A", 15), ("f", "CGOQ]}", 15),
    ("k", "AZ", 15), ("l", "XZ", 15), ("L", "/", 14), ("S", "-\u2013\u2014", 14),
    ("g", "\u2019\u201d", 14), ("\u2018\u201c", "t", 14), ("/", "VY", 13),
    ("T", "\u2018\u2019\u201c\u201d", 13), ("x", "\u2019\u201d", 13),
    ("\u2018\u2019\u201c\u201d", "T", 13), ("L", "z", 12), ("f", "X", 12),
    ("g", "\u2018\u201c", 12), (",.\u2026", "z", 11), ("A", "A", 11), ("V", "\u2019\u201d", 11),
    ("z", ",.\u2026", 11), ("\u2018\u201c", "v", 11), ("\u2019\u201d", "W", 11),
    ("\"'*?", "V", 10), ("&-\u2013\u2014", "cdeoq", 10), ("(", "Xg", 10), (",.\u2026", "X", 10),
    ("A", "z", 10), ("Gbeop", "-\u2013\u2014", 10), ("K", "),.z\u2026", 10), ("L", "x", 10),
    ("V", "\"'*", 10), ("WZ", ")", 10), ("X", ",.z\u2026", 10), ("[{", "j", 10), ("_", "p", 10),
    ("a", ",._\u2026", 10), ("f", "vy", 10), ("g", "Z]}", 10), ("jq", "\u2019\u201d", 10),
    ("l", ",.\u2026", 10), ("r", "CGOQ", 10), ("z", "AX", 10), ("\u2018\u201c", "fy", 10),
    ("/", "W", 9), ("P", "\u2018\u2019\u201c\u201d", 9), ("W", "?", 9), ("Ytz", "\u2019\u201d", 9),
    ("g", "X", 9), ("\u2019\u201d", "VY", 9), ("ac", "A", 8), ("g", ",.\u2026", 8),
    ("r", "fvy", 8), ("w", "\u2018\u201c", 8), ("&", "a", 7), ("T", "W", 7), ("W", "T", 7),
    ("k", "\u2019\u201d", 7), ("l", "J", 7), ("r", "S", 7), ("\"'*", "Yz", 6),
    ("V", "\u2018\u201c", 6), ("W", "\u2018\u2019\u201c\u201d", 6), ("Y", "\"'*\u2018\u201c", 6),
    ("_", "z", 6), ("ac", "Z", 6), ("g", "g", 6), ("t", "A]}", 6), ("u", "\u2019\u201d", 6),
    ("y", "f", 6), ("z", "\"'*_", 6), ("\u2018\u201c", "VWY", 6), (",.\u2026", "a", 5),
    ("A", "X", 5), ("FZ", "\"'*", 5), ("P", "\"'*w", 5), ("V", "V", 5), ("X", "A", 5),
    ("c", "J", 5), ("g", "\"'*y", 5), ("r", "w", 5), ("&", "A", 4), ("-\u2013\u2014", "s", 4),
    ("F", "?", 4), ("T", "VY", 4), ("V", "TW", 4), ("W", "V", 4), ("Y", "?T", 4),
    ("c", "\u2019\u201d", 4), ("l", "z", 4), ("r", "Wt", 4), ("v", "f", 4), ("\"'*", "x", 3),
    ("(", "y", 3), ("AL", "a", 3), ("C", "\"'*\u2018\u2019\u201c\u201d", 3), ("I", "_", 3),
    ("W", "W", 3), ("Z", "\u2018\u2019\u201c\u201d", 3), ("_", "I", 3), ("f", "f", 3),
    ("x", "\"'*", 3), ("z", "\u2018\u201c", 3), ("f", "Z", 2), ("\u2018\u201c", "w", 2),
    ("\"'*", "Z", 1), ("C", "W", 1), ("E", "\u2018\u201c", 1),
    ("F", "\u2018\u2019\u201c\u201d", 1), ("U", "w", 1), ("VW", "Y", 1), ("Y", "VW", 1),
    ("c", "S", 1), ("g", "CGOQw", 1), ("v", "t", 1),
)
_WIDEN_DISPLAY_600: tuple[tuple[str, str, int], ...] = (
    ("\\", "j", 70), ("(", "j", 42), ("[{", "j", 37), ("/", "ij", 27), ("ij", "\\", 27),
    ("f", "\\", 20), ("(", ")", 17), (",", "j", 17), ("/", "TV", 17), ("TV", "\\", 17),
    ("J", "\\", 12), ("f", "\"'\u2018\u2019\u201c\u201d", 11),
    ("\"'\u2018\u2019\u201c\u201d", "ft", 8), ("t", "\"'\u2018\u2019\u201c\u201d", 8),
)
# fmt: on

_TABLES: dict[str, tuple[int, ...]] = {
    SANS_400: _SANS_400,
    SANS_600: _SANS_600,
    DISPLAY_600: _DISPLAY_600,
}
_WIDEN_ROWS: dict[str, tuple[tuple[str, str, int], ...]] = {
    SANS_400: _WIDEN_SANS_400,
    SANS_600: _WIDEN_SANS_600,
    DISPLAY_600: _WIDEN_DISPLAY_600,
}
_ADVANCE: dict[str, dict[str, int]] = {
    face: dict(zip(KEYS, table, strict=True)) for face, table in _TABLES.items()
}
_WIDEN: dict[str, dict[str, int]] = {
    face: {a + b: units for lefts, rights, units in rows for a in lefts for b in rights}
    for face, rows in _WIDEN_ROWS.items()
}
#: A tab or a line break inside a run is painted as a space (a run is one line).
_AS_SPACE = str.maketrans({"\t": " ", "\n": " ", "\r": " "})


def _table_face(face: str) -> str:
    if face not in _ADVANCE:
        raise ValueError(f"no advance table for the face {face!r}; one of {TABLE_FACES}")
    return face


def advance_units(ch: str, face: str) -> int:
    """The advance of ONE character in a table face, in 1/1000 em — the table's own number for
    a key, :data:`UNKNOWN_UNITS` for anything else."""
    return _ADVANCE[_table_face(face)].get(ch, UNKNOWN_UNITS[face])


def widening_units(left: str, right: str, face: str) -> int:
    """How much the face's kerning WIDENS the ordered pair ``left`` + ``right``, in 1/1000 em;
    ``0`` for a pair it leaves alone or tightens."""
    return _WIDEN[_table_face(face)].get(left + right, 0)


def width_units(text: str, face: str) -> int:
    """The upper bound of ``text``'s advance in a table face or ``mono``, in 1/1000 em."""
    run = text.translate(_AS_SPACE)
    if face == MONO:
        return MONO_UNITS * len(run)
    advance, unknown, widen = _ADVANCE[_table_face(face)], UNKNOWN_UNITS[face], _WIDEN[face]
    total = sum(advance.get(ch, unknown) for ch in run)
    return total + sum(widen.get(run[i : i + 2], 0) for i in range(len(run) - 1))


def text_width(text: str, pt: float, face: str = SANS_400, *, track: float = 0.0) -> float:
    """The width ``text`` takes at ``pt`` points in ``face`` — for a table face an UPPER BOUND
    of what Chromium paints (module docstring), for ``mono`` 0.6 em a glyph, for the two
    Helvetica faces the PDF writer's own AFM arithmetic
    (:func:`schedule_forensics.reports.pdf.text_width`). ``track`` is a painter's letter spacing
    in points, added once per character (CSS ``letter-spacing`` trails the last glyph too)."""
    if face in (HELVETICA, HELVETICA_BOLD):
        # the AFM tables live with the PDF writer, which imports the layouts — and the layouts
        # import this module — so the reuse is a call-time import, never a copy of the tables
        from schedule_forensics.reports.pdf import text_width as afm_width

        natural = afm_width(text, pt, face == HELVETICA_BOLD)
    else:
        natural = width_units(text, face) * pt / UNITS_PER_EM
    return natural + track * len(text)


def widest(text: str, pt: float, faces: Iterable[str], *, track: float = 0.0) -> float:
    """The largest :func:`text_width` over ``faces`` — what one layout reserves for a string
    that several painters set in different faces (the larger wins)."""
    return max(text_width(text, pt, face, track=track) for face in faces)
