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
    flat 0.6 charged. Calibri (the .pptx and the Polaris² pages) has no table a
    LAYOUT reads. The plan attack's own measurement, not repeated for this module: its metric twin
    set bold averaged 0.474 em a character over twenty swimlane names against 0.531 for IBM Plex
    Sans 600, but ran wider on one of them (0.816 against 0.812) — evidence that it is usually the
    narrower face, not a bound.

CALIBRI BOLD (LODESTAR 2.10): WHERE A LETTER STANDS, not how much to reserve
    PowerPoint sets a text inside a bar in Calibri Bold, and each of its letters takes the ink
    that the ground under it leaves readable, so its writer asks where they stand
    (:func:`calibri_bold_edges`) and what of each cell is the letter (:func:`side_air`). The
    advances and the kerning pairs are Carlito Bold's (Debian's ``fonts-crosextra-carlito``, 2048
    units an em, read through Pillow 13's HarfBuzz on 2026-12-26): it is made to Calibri's
    advances. LibreOffice kerns these runs and sets pairs like "ft" and "tt" as one glyph, which
    is narrower (measured; the pairs' table holds both). UNVERIFIED: whether PowerPoint does, and
    Calibri's own pairs; so an edge is known at two ends, kerned and not kerned. The air at each
    letter's sides is read from the outlines of the same file, and for the PDF from Liberation
    Sans Bold's, which is made to Helvetica Bold's advances.
"""

from __future__ import annotations

import unicodedata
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

#: Calibri Bold, by Carlito Bold (the module doc): each key's advance in :data:`KEYS`' order, and
#: every pair its kerning moves, tightened (below 0) or widened.
# fmt: off
_CALIBRI_BOLD: tuple[int, ...] = (
    226, 326, 438, 498, 507, 729, 705, 233, 312, 312, 498, 498, 258, 306, 267, 430,
    507, 507, 507, 507, 507, 507, 507, 507, 507, 507, 276, 276, 498, 498, 498, 463,
    898, 606, 561, 529, 630, 488, 459, 637, 631, 267, 331, 547, 423, 874, 659, 676,
    532, 686, 563, 473, 495, 653, 591, 906, 551, 520, 478, 325, 430, 325, 498, 498,
    300, 494, 537, 418, 537, 503, 316, 474, 537, 246, 255, 480, 246, 813, 537, 538,
    537, 537, 355, 399, 347, 537, 473, 745, 459, 474, 397, 344, 475, 344, 498, 226,
    268, 498, 905, 258, 258, 435, 435, 711, 498,
)
_KERN_CALIBRI_BOLD: tuple[tuple[str, str, int], ...] = (
    ("\u2019\u201d", "A", -119), ("Y", ",", -116), ("Y", ".", -112), ("L", "'", -110),
    ("P", ",.", -110), ("V", ".", -95), ("\u2019\u201d", ",", -95), ("L", "\u2018\u201c", -93),
    ("T", ",", -93), (".", "Y\u2018\u201c", -90), ("\u2019\u201d", ".", -90), ("L", "Y", -88),
    ("r", ".", -88), ("T", "c", -87), ("T", "eo", -86), ("W", ".", -86), ("F", ",", -85),
    ("Y", "Ac", -85), ("\u2018\u201c", ".", -85), ("W", ",", -84), ("T", ".", -83),
    ("\u2018\u201c", ",", -83), ("A", "Y", -82), ("A", "\u2018\u201c", -81), ("Y", "o", -81),
    ("Y", "e", -80), ("\u2018\u201c", "A", -80), ("'", ".A", -79), (".A", "'", -79),
    ("F", ".", -79), ("T", "A", -79), ("A", "T", -78), ("L", "V", -78), ("V", ",", -77),
    ("T", "a", -76), ("Y", "g", -75), (".", "\u2019\u201d", -73), ("L", "T", -73), ("rw", ",", -73),
    ("L", "\u2019\u201d", -72), ("T", "dgq", -72), (",", "\u2018\u201c", -71), ("-", "T", -71),
    ("Y", "dq", -71), ("v", ".", -71), ("\u2019\u201d", "co", -71), ("Y", ":", -69),
    (".", "T", -68), ("P", "A", -68), ("T", "-", -68), ("Y", "a", -68), (".", "V", -66),
    ("T", "s", -66), ("Y", "/;", -66), ("\u2019\u201d", "deq", -66), ("'L", "-", -63),
    ("-", "'", -63), ("Y", "s", -62), ("\u2019\u201d", "a", -62), (",", "Y", -61), ("y", ",.", -61),
    ("\u2019\u201d", "g", -61), ("P", "J", -60), (",", "\u2019\u201d", -59), ("T", "/", -59),
    ("v", ",", -59), ("w", ".", -58), ("F", "A", -57), ("L", "W", -56), ("Y", "J", -56),
    ("\u2019\u201d", "Js", -56), ("C", "-", -55), ("V", "a", -55), ("Y", "z", -55), ("W", ";", -54),
    ("Y", "-", -54), ("f", ".", -54), ("F", "J", -53), ("V", "Ac", -53), ("T", "z", -52),
    ("-", ".", -51), ("Ao", "V", -51), ("T", "mnpru", -51), ("V", "e", -51), (",", "TV", -49),
    ("V", "g", -49), ("Y", "mnpru", -49), ("f", ",", -49), (",.", "W", -47), ("-", "V", -47),
    ("V", "/", -47), ("W", "A", -47), ("A", "\u2019\u201d", -46), ("V", "o", -46), ("V", "dq", -45),
    ("/", "A", -44), ("K", "OQ", -44), ("K", "v", -43), ("-", "Y", -42), ("K", "w", -42),
    ("P", "/", -42), ("T", ":;", -42), ("V", "-;s", -42), ("W", "J", -42), ("Y", "x", -42),
    ("\u2018\u201c", "Jc", -42), ("A", "?", -41), ("L", "y", -41), ("'", "o", -40), (".", "-", -40),
    ("K", "y", -40), ("o", "'", -40), ("v", "A", -40), ("A", "W", -39), ("K", "G", -39),
    ("V", "J", -39), ("W", "o", -39), ("Y", "CG", -39), ("\u2018\u201c", "deq", -39),
    ("L", "v", -38), ("V", "z", -38), ("W", "c", -38), ("Y", "OQ", -38), ("K", "C", -37),
    ("T", "x", -37), ("X", "G", -37), ("Y", "y", -37), ("T", "J", -36), ("W", "ae", -36),
    ("X", "v", -36), ("L", "w", -35), (".", "vy", -34), ("B", "Y", -34), ("O", "X", -34),
    ("X", "COQ", -34), ("Y", "v", -34), ("k", "-", -34), ("\u2018\u201c", "o", -34),
    ("\u2019\u201d", "GOQ", -34), ("W", "dqs", -33), ("-", "A", -32), (".", "w", -32),
    ("O", "Y", -32), ("V", "x", -32), ("Wx", "-", -32), ("X", "-wy", -32), ("Y", "f", -32),
    ("n", "'", -32), ("\u2018\u201c", "g", -32), ("\u2019\u201d", "C", -32), ("A", "t", -31),
    ("L", "\xb7", -31), ("T", "vy", -31), ("Y", "w", -31), ("A", "y", -30), ("Q", "Y", -29),
    ("T", "w", -29), ("V", ":", -29), ("V", "mnpru", -28), ("W", "g", -28), ("k", "o", -28),
    ("\u2018\u201c", "a", -28), ("'", "a", -27), ("-", "X", -27), ("/", "s", -27), ("D", "Y", -27),
    ("E", "f", -27), ("F", "/a", -27), ("T", "GOQ", -27), ("U", "A", -27), ("V", "v", -27),
    ("W", "mnpru", -27), ("k", "e", -27), ("E", "vy", -26), ("D", "X", -25), ("K", "t", -25),
    (".Y", "t", -24), ("/", "Jace", -24), ("A", "v", -24), ("B", "X", -24), ("L", "U", -24),
    ("t", "-", -24), ("x", "e", -24), ("D", "A", -23), ("F", "n", -23), ("R", "U", -23),
    ("x", "co", -23), ("/", "go", -22), ("B", "T", -22), ("D", ",.", -22), ("J", "A", -22),
    ("O", ",T", -22), ("P", "-X", -22), ("T", "C", -22), ("X", "dqt", -22), ("Y", "j", -22),
    ("f", "-", -22), ("k", "cdq", -22), ("r", "a", -22), ("Z", "v", -21), (",", "\u2013", -20),
    ("-", "Z", -20), (".", "f", -20), ("E", "-w", -20), ("K", "-c", -20), ("L", "?G", -20),
    ("P", "a", -20), ("Q", "T", -20), ("V", "OQt", -20), ("f", "g", -20), ("o", "Wx", -20),
    ("rv", "-", -20), ("\u2018\u201c", "s", -20), ("\u2019\u201d", "x", -20), ("L", "t", -19),
    ("P", "c", -19), ("RS", "Y", -19), ("X", "eo", -19), ("Z", "w", -19), ("x", "dq", -19),
    ("z", "deq", -19), ("Kf", "deq", -18), ("L", "OQ", -18), ("R", "o", -18), ("Wahmn", "y", -18),
    ("bp", "x", -18), ("z", "c", -18), ("-", "x", -17), (".", "CG", -17), ("A", "U", -17),
    ("BOQ", "V", -17), ("E", "OQeo", -17), ("K", "f", -17), ("V", "G", -17), ("X", "u", -17),
    ("Z", "-Cy", -17), ("f", "c", -17), ("g", "a", -17), ("y", "-", -17), ("z", "o", -17),
    ("\u2019\u201d", "mnpruz", -17), ("'", "O", -16), ("(", "Oo", -16), ("-", "W", -16),
    ("KL", "o", -16), ("O", "')Z", -16), ("P", "eo", -16), ("U", "J", -16), ("V", "C", -16),
    ("e", "x", -16), ("fx", "a", -16), ("o", ")", -16), (",", "t", -15), ("B", "W", -15),
    ("D", "V", -15), ("E", "CGdqt", -15), ("FR", "e", -15), ("G", "Yy", -15), ("O", ".", -15),
    ("Y", "Si", -15), ("Z", "GOQe", -15), ("ahmn", "\u2018\u201c", -15), ("f", "o", -15),
    ("o", ",", -15), ("s\u2019\u201d", "y", -15), ("vy", "a", -15), ("w", "-", -15),
    ("\u2018\u201c", "G", -15), ("A", "OQ", -14), ("D", "T", -14), ("L", "f", -14), ("O", "A", -14),
    ("P", "Z", -14), ("SV", "y", -14), ("ahmns", "v", -14), ("r", "c", -14), ("Ez", "a", -13),
    ("F", "S", -13), ("G", "v", -13), ("K", "Ua", -13), ("U", ".", -13), ("W", "C", -13),
    ("Z", "o", -13), ("ty", "c", -13), (".\u2018\u201c", "OQ", -12), ("A", "-CG", -12),
    ("B", ",x\u2018\u201c", -12), ("D", "JZ", -12), ("E", "Ac", -12), ("F", "Xcos", -12),
    ("L", "C", -12), ("O", "W", -12), ("P", "dq", -12), ("R", "V", -12), ("S", "A", -12),
    ("U", ",", -12), ("V", "f", -12), ("W", "GOQv", -12), ("bp", "z\u2018\u201c", -12),
    ("k", "au", -12), ("r", "dgoqs", -12), ("t", "e", -12), ("v", "c", -12), ("G", "w", -11),
    ("K", "Wmnpru", -11), ("P", "s", -11), ("R", "wy", -11), ("S", "v", -11), ("g", "deq", -11),
    ("r", "e", -11), ("s", "tx", -11), ("t", "dq", -11), ("v", "g", -11), ("w", "a", -11),
    ("y", "deoq", -11), ("-", "y", -10), ("B", "AZftvy", -10), ("D", "W", -10), ("E", "S", -10),
    ("Fv", "dq", -10), ("G", "x", -10), ("J", ",X", -10), ("O", "J", -10), ("R", "OQST", -10),
    ("S", "TV\u2018\u2019\u201c\u201d", -10), ("X", "S\u2019\u201d", -10), ("eo", "z", -10),
    ("f", "sz", -10), ("g", "o", -10), ("s", "\u2018\u201c", -10), ("t", "ao", -10),
    ("x", "u", -10), ("y", "g", -10), ("\u2019\u201d", "vw", -10), ("R", "v", -9), ("S", "Xw", -9),
    ("ahmn", "tx", -9), ("e", "y", -9), ("v", "eoz", -9), ("w", "c", -9), ("z", "s", -9),
    ("R", "G", -8), ("V", "S", -8), ("ahmnz", "w", -8), ("k", "s", -8), ("s", "f", -8),
    ("w", "ego", -8), ("-", "fv", -7), (".", "U", -7), ("C", "GOQ", -7), ("F", "CGOQZ", -7),
    ("J", ".", -7), ("K", "Ss", -7), ("O", "x\u2018\u201c", -7), ("QS", "W", -7), ("R", "CW", -7),
    ("W", "X", -7), ("Z", "Acdq", -7), ("e", "ft\u2018\u201c", -7), ("g", "ct", -7), ("s", "z", -7),
    ("w", "dq", -7), ("x", "s", -7), ("z", "vy", -7), ("D", "\u2018\u201c", -6), ("P", "Y", -6),
    ("Z", "WY", -6), ("c", "a", -6), ("o", "y", -6), ("wy", "sz", -6), ("EY", "Z", -5),
    ("G", "TV", -5), ("H", "\u2018\u201c", -5), ("O", "z", -5), ("P", "V", -5), ("TW", "S", -5),
    ("Z", "as", -5), ("ahmn", "f", -5), ("bp", "fsvwy", -5), ("c", "o", -5), ("e", "vw", -5),
    ("k", "t", -5), ("s", "w", -5), ("z", "fgu", -5), ("\u2019\u201d", "j", -5), ("G", "W", -4),
    ("S", "-J", -4), ("bp", "t", -4), ("C", ",", -3), ("P", "T", -3), ("X", "g", -3),
    ("o", "v", -3), ("v", "s", -3), ("o", "w", -2), ("Q", "X", 2), ("\u2019\u201d", "i", 2),
    ("f", "w", 3), ("w", "ft", 3), ("V", "V", 4), ("q", "g", 4), ("r", "y", 4), ("(", "g", 5),
    (".", "z", 5), ("C", "T", 5), ("DF", "\u2019\u201d", 5), ("R", ".", 5), ("f", "y", 5),
    ("v", "t", 5), ("y", "fty", 5), ("QW", "\u2019\u201d", 6), ("rwy", "w", 6),
    ("t", "\u2018\u201c", 6), (".", "A", 7), ("A", ".", 7), ("C", "J\u2018\u201c", 7),
    ("O", "\u2019\u201d", 7), ("P", "fty", 7), ("v", "fvwy", 7), ("w", "vy", 7), ("y", "v", 7),
    ("\u2018\u201c", "W", 7), ("g", "g", 8), (",", "X", 9), ("g", "\u2018\u201c", 9), ("r", "v", 9),
    ("P", "\u2018\u201c", 10), ("Y", "\u2019\u201d", 10), ("f", "v", 10), ("\u2019\u201d", "Y", 10),
    ("Q", "x", 11), ("+", "+", 12), (".", "g", 12), ("?ijz", "\u2019\u201d", 12), ("A", ",", 12),
    ("FVWYZ", "?", 12), ("T", "T\u2018\u201c", 12), ("rvwy", "\u2018\u201c", 12),
    ("\u2019\u201d", "T", 12), ("A", "J", 14), (",", "A", 15), ("Lg", ",", 15), ("Q", ")}", 15),
    ("f", ")", 15), ("'", "VWY", 16), ("LQ", "J", 16), ("VWY", "'", 16), ("Z", "\u2019\u201d", 16),
    (".", "J", 17), ("Q", "]", 17), ("f", "\u2018\u201c", 17), ("x", "\u2019\u201d", 17),
    ("TV", "\u2019\u201d", 18), ("\u2018\u201c", "Y", 19), (",", "J", 22),
    ("P", "\u2019\u201d", 22), ("\u2018\u201c", "V", 22), ("L", ".", 23), ("f", "'", 23),
    ("(", "j", 24), ("Q", "g", 27), ("t", "\u2019\u201d", 27), ("Q", ";", 29), ("g", "/", 29),
    ("vw", "\u2019\u201d", 29), ("C", "\u2019\u201d", 30), ("y", "\u2019\u201d", 32),
    ("g", "\u2019\u201d", 34), ("r", "\u2019\u201d", 37), ("\u2018\u201c", "T", 37), ("Q", "j", 39),
    ("f", "\u2019\u201d", 44), ("Q", ",", 46), ("Q", "/", 54),
    # two letters set as one glyph
    ("t", "t", -37), ("f", "f", -32), ("t", "f", -30), ("f", "t", -27), ("f", "j", -18),
    ("f", "k", -9), ("f", "bhil", -8), ("t", "i", -7),
)
#: The air at the left and the right of each letter in its cell, by :data:`KEYS`: Carlito Bold's.
_CALIBRI_BOLD_AIR: tuple[tuple[int, int], ...] = (
    (0, 0), (88, 88), (63, 91), (8, 5), (48, 47), (25, 25), (31, -3), (63, 63), (61, 47), (47, 61),
    (94, 95), (18, 19), (58, 55), (30, 30), (59, 59), (-9, -10), (21, 21), (67, 38), (34, 35),
    (37, 28), (7, 15), (29, 51), (33, 22), (40, 26), (30, 30), (54, 21), (64, 63), (63, 63),
    (40, 83), (39, 39), (83, 40), (48, 46), (91, 87), (2, 0), (58, 33), (21, 10), (57, 23),
    (58, 34), (53, 24), (26, 42), (55, 55), (69, 69), (7, 47), (47, 2), (53, 17), (68, 68),
    (60, 60), (23, 23), (56, 26), (28, -26), (58, 10), (19, 30), (9, 9), (55, 55), (0, 0), (4, 4),
    (3, 3), (-7, -7), (17, 15), (72, 55), (-14, -2), (55, 72), (19, 19), (0, 0), (38, 34), (36, 52),
    (61, 31), (27, 10), (31, 61), (31, 30), (10, 3), (23, 11), (61, 52), (44, 45), (-32, 48),
    (52, 6), (61, 61), (62, 54), (61, 52), (30, 30), (60, 31), (31, 60), (54, 15), (25, 25),
    (9, 15), (52, 61), (5, 5), (3, 3), (8, 8), (1, 5), (27, 26), (42, 63), (189, 189), (63, 42),
    (20, 20), (0, 0), (41, 41), (72, 72), (87, 87), (68, 47), (63, 52), (68, 64), (63, 69),
    (59, 59), (55, 56),
)
#: The same of Liberation Sans Bold, for Helvetica Bold (the PDF).
_HELVETICA_BOLD_AIR: tuple[tuple[int, int], ...] = (
    (0, 0), (94, 95), (66, 66), (17, 16), (13, 14), (25, 26), (44, 31), (53, 52), (50, 1), (1, 50),
    (3, 1), (42, 41), (68, 67), (39, 40), (68, 69), (10, 10), (40, 41), (63, 28), (35, 40),
    (23, 36), (15, 5), (31, 28), (37, 36), (43, 44), (32, 31), (35, 37), (96, 96), (95, 95),
    (42, 41), (42, 41), (42, 41), (46, 58), (57, 58), (25, 26), (67, 45), (41, 27), (67, 42),
    (67, 39), (67, 37), (41, 62), (67, 67), (67, 67), (15, 68), (67, 9), (67, 31), (67, 67),
    (67, 67), (41, 42), (67, 34), (41, 42), (67, 21), (29, 39), (11, 11), (60, 61), (7, 7), (1, 1),
    (9, 9), (17, 16), (30, 29), (56, 12), (10, 9), (12, 56), (22, 22), (-10, -9), (32, 52),
    (29, -6), (66, 41), (39, 29), (41, 66), (39, 34), (17, -2), (41, 67), (70, 62), (70, 71),
    (-16, 70), (70, -1), (70, 71), (66, 62), (66, 62), (39, 39), (66, 41), (41, 67), (66, 15),
    (35, 41), (12, 12), (62, 66), (4, 4), (-3, -2), (7, 7), (8, 5), (40, 36), (16, 21), (76, 76),
    (21, 15), (40, 38), (0, 0), (69, 124), (30, 31), (0, 0), (68, 68), (68, 68), (74, 74), (74, 74),
    (110, 113), (42, 41),
)
# fmt: on

#: The air at each side of a letter no table here knows, in 1/1000 em (R-A196-6).
_UNKNOWN_AIR = (70, 70)
#: Calibri Bold, for :func:`side_air` alone: no layout asks for its widths.
CALIBRI_BOLD = "calibri-bold"
_AIR = {
    CALIBRI_BOLD: dict(zip(KEYS, _CALIBRI_BOLD_AIR, strict=True)),
    HELVETICA_BOLD: dict(zip(KEYS, _HELVETICA_BOLD_AIR, strict=True)),
}
_CALIBRI = dict(zip(KEYS, _CALIBRI_BOLD, strict=True))
_KERN_CALIBRI = {a + b: k for lefts, rights, k in _KERN_CALIBRI_BOLD for a in lefts for b in rights}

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


def side_air(ch: str, face: str) -> tuple[float, float]:
    """The air at the left and the right of ``ch`` in its cell, in em, in :data:`CALIBRI_BOLD` or
    :data:`HELVETICA_BOLD`: what is left of the cell is the letter's ink. An accented letter has
    its plain one's; one no table knows has 0.07 em a side."""
    plain = unicodedata.normalize("NFD", ch.translate(_AS_SPACE))[0]
    left, right = _AIR[face].get(plain, _UNKNOWN_AIR)
    return left / UNITS_PER_EM, right / UNITS_PER_EM


def calibri_bold_edges(text: str) -> list[tuple[float, float]] | None:
    """Where the letters of ``text`` stand in Calibri Bold, in em from its start: for each letter
    its left edge, then the text's end, each as ``(kerned, not kerned)``. An accented letter is as
    wide as its plain one. ``None``: a character no table here knows, so nothing is known of what
    follows it."""
    keys = []
    for ch in text.translate(_AS_SPACE):
        split = unicodedata.normalize("NFD", ch)
        plain = split[0]
        if plain not in _CALIBRI or not all(map(unicodedata.combining, split[1:])):
            return None
        keys.append(plain)
    kerned = plainly = 0
    out = []
    for i, key in enumerate(keys):
        kerned += _KERN_CALIBRI.get(keys[i - 1] + key, 0) if i else 0
        out.append((kerned / UNITS_PER_EM, plainly / UNITS_PER_EM))
        kerned, plainly = kerned + _CALIBRI[key], plainly + _CALIBRI[key]
    return [*out, (kerned / UNITS_PER_EM, plainly / UNITS_PER_EM)]
