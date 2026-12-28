"""Marco — the robot the program is named after, drawn as vectors (ADR-0597).

The operator's own picture (2026-12-21, sent again 2026-12-28), redrawn by hand as shapes so that
it is sharp at any size and has JOINTS: a shoulder, an elbow, a wrist, a neck. On the launch page
Marco points at the plan on the clipboard, then at the person who opened the program, winks, and
holds that pose. The motion is CSS alone (``static/lodestar_launch.css``): it plays once, in under
five seconds, and ``prefers-reduced-motion`` shows the last pose, still. This module is the
drawing: no script, no request, no colour. Every shape names a paint by class (``mk-*``,
``static/lodestar_studio.css``) and every paint is a ``--marco-*`` token.

How it is built: a part that moves is a group whose own origin is its joint (an outer ``<g>`` with
a ``transform`` attribute places the joint; the inner one, which the style sheet turns, is at
``0 0``). The arm that points is drawn twice: from the side (``mk-side``), and end-on for the
pose that points out of the page (``mk-front``) — a hand pointing at you is another picture, not
the same one turned.

Std-lib only (strings), so the standalone program carries it verbatim.
"""

from __future__ import annotations

# ── the parts, back to front ─────────────────────────────────────────────────────────────────

_SHADOW = "<ellipse class=mk-ground cx=533 cy=759 rx=187 ry=29 />"

_PACK = (
    '<path class="mk-cobalt mk-l" d="M585 382C620 364 690 365 693 402L697 500C700 545 694 584 650 585'
    'L620 587L600 560Z"/>'
    '<path class=mk-blue d="M653 398C676 386 686 396 687 412L693 535C692 562 682 574 668 575C658 568 '
    '656 540 656 510Z"/>'
    '<path class="mk-tan-deep mk-l" d="M667 502C667 494 700 487 705 492C709 497 708 510 707 520L708 '
    '548C706 558 690 561 678 559C668 557 666 552 666 545Z"/>'
    '<path class="mk-tan mk-l" d="M667 502C667 494 700 487 705 492C709 497 708 507 706 516C692 528 '
    '675 522 667 502Z"/><circle class="mk-steel mk-l" cx=694 cy=511 r=4.5 />'
)

#: One leg, the one on the left; the other is its mirror.
_LEG = (
    '<path class="mk-steel mk-l" d="M466 592C462 612 460 630 458 648L486 652C489 636 494 620 500 '
    '606Z"/><path class=mk-ring d="M463 612L495 621M460 631L490 638"/>'
    '<path class="mk-shell mk-l" d="M441 657C436 680 430 700 424 712C408 720 398 735 397 748L398 '
    '758C420 772 490 770 512 752C514 720 508 680 502 657C498 647 446 647 441 657Z"/>'
    '<path class=mk-shade d="M494 655C503 685 507 715 508 738L496 742C498 710 492 680 486 654Z"/>'
    '<path class="mk-blue mk-l" d="M397 742C430 753 490 751 512 738L512 752C490 770 420 772 398 '
    '758Z"/><path class=mk-line d="M412 722C432 700 474 704 484 744"/>'
    '<path class=mk-gloss d="M421 722C426 716 434 713 441 713C433 718 427 724 423 731Z"/>'
    '<path class=mk-gloss d="M452 672C448 684 444 695 440 703L448 703C452 694 455 683 458 672Z"/>'
    '<ellipse class="mk-blue mk-l" cx=497 cy=716 rx=7.5 ry=13 />'
    '<circle class="mk-blue mk-l" cx=466 cy=650 r=17 /><circle class=mk-gloss cx=461 cy=644 r=5 />'
)

_TORSO = (
    '<path class="mk-shell mk-l" d="M470 398C435 402 422 450 424 500C426 545 440 575 460 600C480 620 '
    "505 628 530 628C565 628 600 612 618 590C640 565 646 530 645 490C645 440 630 405 600 396Z"
    '"/><path class=mk-shade d="M641 520C637 560 612 600 575 616C605 600 622 560 624 530ZM462 600C500 '
    '630 570 632 612 594C575 612 505 614 462 600Z"/>'
    '<path class=mk-gloss d="M441 462C443 445 449 432 456 424L466 428C458 438 453 450 451 466Z"/>'
    '<path class=mk-seam d="M511 430L507 446M430 508L445 517L449 560M628 510L581 519L571 573'
    'M470 577L486 616M555 582L553 614"/>'
    "<g class=mk-rivet><circle cx=438 cy=522 r=2.6 /><circle cx=443 cy=552 r=2.6 />"
    "<circle cx=587 cy=527 r=2.6 /><circle cx=580 cy=563 r=2.6 /><circle cx=466 cy=583 r=2.6 />"
    '<circle cx=559 cy=590 r=2.6 /></g><path class=mk-line d="M433 556C480 584 590 586 636 552"/>'
    '<ellipse class="mk-blue mk-l" cx=532 cy=411 rx=57 ry=18 />'
    '<path class="mk-steel-deep mk-l" d="M497 396L567 396C567 420 497 420 497 396Z"/>'
    # the two straps
    '<path class="mk-red mk-l" d="M468 399C446 397 428 420 423 446C420 462 421 476 424 488C430 450 '
    '446 420 468 403Z"/>'
    '<path class="mk-cobalt mk-l" d="M604 509C614 525 630 540 645 544L650 523C636 518 625 508 618 '
    '498Z"/><path class="mk-red mk-l" d="M622 397C600 397 587 425 588 455C589 485 598 505 606 512'
    'L619 500C612 488 610 470 611 450C612 425 620 410 634 409C632 401 628 397 622 397Z"/>'
)

#: The compass on the chest. Its needle (``mk-needle``) swings as Marco turns.
_COMPASS = (
    "<circle class=mk-shade cx=510 cy=506 r=57 />"
    '<circle class="mk-gold mk-l" cx=509 cy=502 r=55 />'
    '<path class=mk-gold-deep d="M546 466C566 492 560 530 532 548C552 526 556 494 546 466Z"/>'
    '<circle class="mk-paper mk-l" cx=509 cy=502 r=42 />'
    '<path class=mk-line d="M509 466v8M509 530v8M473 502h7M538 502h7"/>'
    '<g transform="translate(509 502)"><g class=mk-needle>'
    '<path class="mk-red mk-l3" d="M23 -27L-8 -6L8 6Z"/>'
    '<path class="mk-blue mk-l3" d="M-23 27L-8 -6L8 6Z"/>'
    '<circle class="mk-paper mk-l3" r=4.5 /></g></g>'
)


def _flag(x: float, y: float, paint: str) -> str:
    return (
        f'<path class="{paint} mk-l3" d="M{x} {y - 40}l27 2l-7 8l9 9l-29 0Z"/>'
        f'<path class=mk-line3 d="M{x} {y - 40}V{y}"/>'
        f'<circle class="mk-red mk-l3" cx={x} cy={y} r=7 />'
    )


#: The arm that holds the clipboard, the clipboard (in its own frame, turned as one) and the
#: fingers round its edge.
_BOARD = (
    '<ellipse class="mk-blue mk-l" cx=420 cy=452 rx=15 ry=29 />'
    '<path class="mk-steel mk-l" d="M421 456L388 482L396 516L427 490Z"/>'
    '<g transform="translate(328 512) rotate(-12.5)">'
    '<rect class="mk-tan-deep mk-l" x=-79 y=-103 width=158 height=206 rx=13 />'
    '<path class=mk-tan d="M-74 -92Q-74 -98 -68 -98H68Q74 -98 74 -92V-90H-74Z"/>'
    '<rect class="mk-paper mk-l3" x=-65 y=-88 width=130 height=176 rx=2 />'
    '<path class=mk-route d="M-38 -26C-15 -40 10 -30 24 -5C20 20 -25 15 -33 40C-30 60 0 70 25 66"/>'
    "<circle class=mk-route-dot cx=-33 cy=40 r=7.5 />"
    f"{_flag(-38, -26, 'mk-blue')}{_flag(24, -5, 'mk-red')}{_flag(25, 66, 'mk-red')}"
    '<path class="mk-steel mk-l" d="M-35 -83V-99Q-35 -106 -28 -107L-16 -108C-16 -124 -10 -131 0 '
    '-131C10 -131 16 -124 16 -108L28 -107Q35 -106 35 -99V-83Z"/>'
    '<circle class="mk-paper mk-l3" cy=-114 r=5 /></g>'
    '<path class="mk-steel-deep mk-l" d="M238 512C228 520 230 536 240 540C236 552 246 566 258 570'
    'L268 560L256 505Z"/>'
    '<rect class="mk-steel mk-l" x=241 y=502 width=32 height=20 rx=10 />'
    '<rect class="mk-steel mk-l" x=244 y=523 width=34 height=20 rx=10 />'
    '<rect class="mk-steel mk-l" x=249 y=544 width=31 height=20 rx=10 />'
)

#: The pointing arm from the side, along +x from the shoulder: an upper arm, then (from the elbow)
#: a forearm, then (from the wrist) the hand with its first finger out.
_SIDE_ARM = (
    '<path class="mk-steel mk-l" d="M2 -17H64V17H2Z"/><path class=mk-ring d="M24 -16v32M44 -16v32"/>'
    '<g transform="translate(58 0)"><g class=mk-fore>'
    '<g transform="translate(84 0)"><g class=mk-hand>'
    '<path class="mk-steel mk-l" d="M-4 -31L56 -31C74 -31 74 -5 56 -5L-4 -5Z"/>'
    '<path class=mk-ring d="M22 -30v24M42 -30v24"/>'
    '<path class=mk-gloss d="M46 -26H56C61 -26 63 -22 63 -20C58 -22 52 -22 46 -21Z"/>'
    '<path class="mk-blue mk-l" d="M-10 -33C10 -34 18 28 2 32L-12 33Z"/>'
    '<rect class="mk-steel-deep mk-l" x=14 y=10 width=26 height=21 rx=10 />'
    '<rect class="mk-steel mk-l" x=20 y=-6 width=26 height=21 rx=10 />'
    '<rect class="mk-steel mk-l" x=-2 y=-10 width=34 height=22 rx=11 transform="rotate(14)"/>'
    "</g></g>"
    '<path class="mk-shell mk-l" d="M2 -21C22 -37 58 -40 82 -34C91 -14 91 14 84 33C58 44 22 41 4 27'
    'C-4 12 -5 -8 2 -21Z"/><path class=mk-shade d="M5 24C28 34 62 34 86 20C86 26 85 30 84 33C58 44 22 '
    '41 5 24Z"/><path class=mk-seam d="M4 6L86 2"/>'
    "<g class=mk-rivet><circle cx=22 cy=13 r=2.8 /><circle cx=68 cy=11 r=2.8 /></g>"
    '<path class=mk-gloss d="M18 -20C34 -29 52 -31 68 -29L68 -22C52 -24 36 -21 24 -14Z"/></g></g>'
)

#: The same arm end-on: the sleeve behind the fist, the three curled fingers beside the first one,
#: the thumb under it, and the first finger straight at the reader — three joints, each nearer and
#: larger than the one behind it, so that its round tip is the largest thing there.
_FRONT_HAND = (
    '<circle class="mk-shell mk-l" cx=22 cy=2 r=52 />'
    '<path class=mk-shade d="M68 -18C76 16 56 50 24 52C42 40 58 18 68 -18Z"/>'
    '<circle class="mk-blue mk-l" cx=19 cy=5 r=41 />'
    '<path class="mk-steel-deep mk-l" d="M-22 4C-22 -22 0 -36 26 -34C52 -30 64 -10 62 12C60 38 44 52 '
    '16 52C-10 52 -24 34 -22 4Z"/>'
    '<rect class="mk-steel mk-l" x=44 y=-8 width=22 height=40 rx=11 />'
    '<rect class="mk-steel mk-l" x=27 y=-10 width=24 height=50 rx=12 />'
    '<rect class="mk-steel mk-l" x=8 y=-10 width=25 height=57 rx=12 />'
    '<path class="mk-steel mk-l" d="M-26 34C-14 30 16 34 26 42C34 52 24 62 12 60L-16 55C-30 51 -36 40 -26 '
    '34Z"/>'
    '<circle class="mk-steel-deep mk-l" cx=14 cy=-31 r=20 />'
    '<circle class="mk-steel mk-l" cx=3 cy=-20 r=24.5 />'
    '<circle class="mk-steel mk-l" cx=-14 cy=-2 r=31 />'
    "<circle class=mk-steel-pale cx=-17 cy=-5 r=22 />"
    '<path class=mk-gloss d="M-34 -10C-32 -22 -22 -28 -11 -27C-20 -23 -27 -17 -29 -8Z"/>'
)

_HEAD_BACK = (
    '<path class="mk-steel mk-l" d="M651 163H660L665 238L650 222Z"/>'
    '<circle class="mk-red mk-l" cx=655 cy=151 r=14 /><circle class=mk-gloss cx=651 cy=146 r=4.5 />'
    '<path class="mk-blue mk-l" d="M660 236C682 238 690 262 690 285C690 308 680 322 664 323Z"/>'
    '<path class="mk-steel mk-l" d="M365 188L375 187L390 252L377 256Z"/>'
    '<circle class="mk-red mk-l" cx=368 cy=175 r=14 /><circle class=mk-gloss cx=364 cy=170 r=4.5 />'
)

_HEAD = (
    '<path class="mk-shell mk-l" d="M386 285C384 215 440 164 530 163C610 163 668 215 670 290C672 352 '
    '612 394 540 394C450 394 392 352 386 285Z"/>'
    '<path class=mk-shade d="M392 322C430 382 604 388 666 312C658 366 606 391 540 391C468 391 412 366 '
    '392 322Z"/><path class=mk-shade d="M462 190C500 205 540 176 580 180C600 183 612 190 620 194C604 '
    '176 590 168 568 167C540 168 505 190 462 190Z"/>'
    '<path class=mk-seam d="M485 193C492 200 497 209 501 219M585 173C595 186 598 200 599 213M421 298'
    'L441 296"/>'
    '<path class=mk-gloss d="M416 240C422 224 434 209 446 200L454 206C444 216 435 228 430 243Z"/>'
    '<path class="mk-visor mk-l" d="M442 290C440 240 456 226 500 218C550 210 590 211 615 216C645 223 '
    '657 255 656 290C655 325 635 342 600 352C565 362 530 363 495 360C458 356 444 335 442 290Z"/>'
    '<path class=mk-glass d="M622 223C642 234 650 262 649 292C648 316 639 330 630 336C641 318 644 300 '
    '643 284C642 258 636 238 622 223Z"/>'
)

_EAR = (
    '<path class="mk-blue mk-l" d="M391 249C370 250 357 275 358 302C359 330 375 348 402 349C415 349 '
    '420 330 420 300C420 270 410 250 391 249Z"/>'
    '<ellipse class="mk-red mk-l" cx=376 cy=301 rx=15.5 ry=33 />'
    "<ellipse class=mk-gloss cx=374 cy=287 rx=6 ry=12 />"
)

_CAP = (
    '<path class="mk-tan mk-l" d="M466 106C466 92 478 88 488 89C497 89 501 95 501 99Z"/>'
    '<path class="mk-tan mk-l" d="M410 205C400 150 430 97 510 94C555 93 582 115 593 143L438 187C428 '
    '190 418 196 410 205Z"/>'
    '<path class=mk-tan-deep d="M413 198C406 150 430 112 466 101C442 122 436 150 440 183C430 186 420 '
    '191 413 198Z"/>'
    '<path class="mk-cobalt mk-l" d="M438 187C460 160 510 135 575 134L588 137L593 144C545 143 490 '
    '160 457 185Z"/>'
    '<path class="mk-tan mk-l" d="M455 186C490 155 545 143 592 144C615 147 634 156 637 168C638 176 630 '
    '181 621 182C605 172 590 166 570 165C545 164 510 188 475 188C465 188 458 187 455 186Z"/>'
    '<path class=mk-tan-deep d="M576 165C598 158 620 161 633 170C631 176 627 179 621 179C606 171 592 '
    '166 576 165Z"/>'
    '<path class=mk-stitch d="M476 106C456 125 453 148 456 168M508 98C525 106 535 118 542 133"/>'
    "<circle class=mk-stitch cx=432 cy=161 r=4 />"
)

#: The face, moved as one: the eyes (``mk-eyes`` blinks both; ``mk-wink`` closes one) and the
#: mouth, a small smile that opens (``mk-grin``) as Marco turns to the reader.
_FACE = (
    "<g class=mk-eyes><ellipse class=mk-eye cx=504 cy=284 rx=20 ry=28 />"
    "<circle class=mk-glint cx=498 cy=272 r=8 />"
    '<g transform="translate(610 274)"><g class=mk-wink><ellipse class=mk-eye rx=19 ry=27 />'
    "<circle class=mk-glint cx=-6 cy=-11 r=7.5 /></g>"
    '<path class=mk-lid d="M-18 5Q0 -13 18 5"/></g></g>'
    '<g transform="translate(561 315)"><g class=mk-grin>'
    '<path class=mk-eye d="M-28 1Q0 6 28 -3Q26 22 -1 23Q-24 22 -28 1Z"/></g></g>'
)


def figure() -> str:
    """Marco, whole: the picture the launch page shows (``.ls-marco`` animates it)."""
    leg = f'{_LEG}<g transform="matrix(-1 0 0 1 1066 0)">{_LEG}</g>'
    return (
        '<svg class=mk viewBox="212 78 634 716" aria-hidden=true focusable=false>'
        f"{_SHADOW}<g class=mk-body>{_PACK}</g>{leg}"
        f"<g class=mk-body>{_TORSO}{_COMPASS}"
        '<g transform="translate(532 392)"><g class=mk-head><g transform="translate(-532 -392)">'
        f"{_HEAD_BACK}{_HEAD}<g class=mk-face>{_FACE}</g>{_EAR}{_CAP}</g></g></g>"
        f"<g class=mk-board>{_BOARD}</g>"
        '<g transform="translate(636 450)"><g class=mk-side><g class=mk-upper>'
        f"{_SIDE_ARM}</g></g>"
        '<ellipse class="mk-blue mk-l" rx=24 ry=33 /><ellipse class=mk-gloss cx=-6 cy=-17 rx=8 ry=6 />'
        "</g>"
        f'<g transform="translate(712 474) scale(1.22)"><g class=mk-front>{_FRONT_HAND}</g></g></g></svg>'
    )


def head() -> str:
    """Marco's head alone: the mark in the studio's header, where the ✦ stood."""
    return (
        '<svg class="mk mk-mark" viewBox="346 80 352 322" aria-hidden=true focusable=false>'
        f"{_HEAD_BACK}{_HEAD}{_FACE}{_EAR}{_CAP}</svg>"
    )


def silhouette() -> str:
    """The head in ONE colour, the text's own: for the page shown after Quit, which has no style
    sheet left to name a paint and no colour of its own (the design system's no-hex rule)."""
    return (
        '<svg viewBox="346 80 352 322" width=34 height=31 aria-hidden=true focusable=false '
        'fill="currentColor"><path fill-rule="evenodd" d="M386 285C384 240 405 205 410 200C400 150 430 '
        "97 510 94C555 93 582 115 593 143C625 148 640 160 636 176C660 205 670 245 670 290C672 352 612 "
        "394 540 394C450 394 392 352 386 285ZM442 290C444 335 458 356 495 360C530 363 565 362 600 352"
        'C635 342 655 325 656 290C657 255 645 223 615 216C590 211 550 210 500 218C456 226 440 240 442 290Z"/>'
        "<ellipse cx=504 cy=284 rx=20 ry=28 /><ellipse cx=610 cy=274 rx=19 ry=27 />"
        "<circle cx=368 cy=175 r=16 /><circle cx=655 cy=151 r=16 />"
        '<path d="M362 185H374L390 252H377ZM649 163H661L668 240L650 222Z"/></svg>'
    )


def wordmark() -> str:
    """The name as the operator's picture writes it: round letters, two joined nodes in the last
    two. The letters take the text's colour, so each view paints them."""
    return (
        '<svg class=mk-word viewBox="0 0 422 118" aria-hidden=true focusable=false>'
        '<path class=mk-word-ink d="M14 104V20L56 74L98 20V104M184 48V104M217 104V76C217 56 227 48 '
        '242 48M316 57A29 29 0 1 0 316 95"/>'
        "<circle class=mk-word-ink cx=155 cy=76 r=29 /><circle class=mk-word-ink cx=380 cy=76 r=29 />"
        '<path class=mk-word-wire d="M296 76H324M356 76H380"/>'
        "<circle class=mk-word-node cx=296 cy=76 r=8 /><circle class=mk-word-node cx=380 cy=76 r=8 />"
        "</svg>"
    )
