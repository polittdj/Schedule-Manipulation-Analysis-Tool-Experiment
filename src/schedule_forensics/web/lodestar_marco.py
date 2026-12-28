"""Marco — the robot the program is named after, drawn as vectors (ADR-0597).

The operator's own picture (2026-12-21, sent again 2026-12-28), drawn again by hand as shapes so
that it is sharp at any size and has JOINTS. Two sessions drew him; the operator chose this one
("Use robot B", 2026-12-28), with the size and the movement of its preview.

On the launch page (:func:`figure`) he hops in, taps the plan on his clipboard while its route
draws itself, points at the person who opened the program, and ends in the picture's own pose: nine
seconds, once. Then he only breathes and blinks, and a small button stops all of it. The motion is
CSS (``static/lodestar_launch.css``); every rule outside its keyframes is the last pose, so he is a
whole, still picture wherever nothing moves (reduced motion, scripting off).

Three drawings of the arm that points (``m-poseA`` at the clipboard, ``m-poseB`` at the reader,
``m-poseC`` out to the side): a hand pointing at you is another picture, not the same one turned.

He is an ILLUSTRATION, so his paints are fixed, in every view, and stand here (gradients: nothing
reads them but this drawing). What the page round him needs from the view is two tokens: the ink of
the name's letters (``--marco-word``) and the light behind him (``--marco-glow``). No ``style=``
attribute, no script, no request; std-lib only (strings), so the standalone program carries it
verbatim. He is never on a slide, a PowerPoint, a PDF, a workbook or a printed page.
"""

from __future__ import annotations

#: The outline, the thin line inside a part, and the seam of a shell.
_LINE = 'stroke="#132a4c" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"'
_THIN = (
    'fill="none" stroke="#132a4c" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"'
)
_SEAM = 'fill="none" stroke="#8d9cb3" stroke-width="2.4" stroke-linecap="round"'


def _rivets(*p: tuple[int, int]) -> str:
    return "".join(
        f'<circle cx="{x}" cy="{y}" r="3" fill="#8fa0b8"/><circle cx="{x - 0.8}" cy="{y - 0.9}" r="1.1" fill="#fff"/>'
        for x, y in p
    )


#: The drawing's paints. Their ids (``m…``) are why :func:`figure` stands on a page ONCE.
DEFS = """<defs>
<radialGradient id="mWhite" cx=".36" cy=".26" r=".85"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#f3f6fb"/><stop offset=".8" stop-color="#d6deea"/><stop offset="1" stop-color="#b3c0d3"/></radialGradient>
<linearGradient id="mBoot" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#eef2f8"/><stop offset="1" stop-color="#bac7d8"/></linearGradient>
<linearGradient id="mArm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#edf1f7"/><stop offset="1" stop-color="#b4c1d4"/></linearGradient>
<linearGradient id="mTube" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9d3df"/><stop offset=".45" stop-color="#9dabbd"/><stop offset="1" stop-color="#66778f"/></linearGradient>
<linearGradient id="mTubeV" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#c9d3df"/><stop offset=".5" stop-color="#9dabbd"/><stop offset="1" stop-color="#66778f"/></linearGradient>
<radialGradient id="mBlue" cx=".34" cy=".28" r=".85"><stop offset="0" stop-color="#7db8ea"/><stop offset=".45" stop-color="#3a80c8"/><stop offset="1" stop-color="#1c4c92"/></radialGradient>
<linearGradient id="mPack" x1="0" y1="0" x2="1" y2=".7"><stop offset="0" stop-color="#3f7fca"/><stop offset=".5" stop-color="#2560ae"/><stop offset="1" stop-color="#153f80"/></linearGradient>
<radialGradient id="mRed" cx=".35" cy=".28" r=".85"><stop offset="0" stop-color="#ff9a80"/><stop offset=".4" stop-color="#ee4b36"/><stop offset="1" stop-color="#b52419"/></radialGradient>
<linearGradient id="mStrap" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f8644c"/><stop offset="1" stop-color="#c62d20"/></linearGradient>
<linearGradient id="mCap" x1=".2" y1="0" x2=".7" y2="1"><stop offset="0" stop-color="#e2bd86"/><stop offset=".5" stop-color="#c99c60"/><stop offset="1" stop-color="#a17439"/></linearGradient>
<linearGradient id="mBrim" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#e6c391"/><stop offset="1" stop-color="#b3853f"/></linearGradient>
<linearGradient id="mVisor" x1="0" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#1d3f5f"/><stop offset=".45" stop-color="#0f2740"/><stop offset="1" stop-color="#081828"/></linearGradient>
<radialGradient id="mEye" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#d2fbff"/><stop offset=".45" stop-color="#76e2ea"/><stop offset="1" stop-color="#35b3c6"/></radialGradient>
<linearGradient id="mGold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd98c"/><stop offset=".5" stop-color="#e5a43c"/><stop offset="1" stop-color="#ab6d17"/></linearGradient>
<radialGradient id="mFace" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#fffdf6"/><stop offset="1" stop-color="#f0e2c4"/></radialGradient>
<linearGradient id="mWood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cf9a62"/><stop offset="1" stop-color="#94602f"/></linearGradient>
<linearGradient id="mPaper" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fffdf7"/><stop offset="1" stop-color="#f6ead2"/></linearGradient>
<radialGradient id="mShadow"><stop offset="0" stop-color="#7a5a34" stop-opacity=".42"/><stop offset=".6" stop-color="#a98758" stop-opacity=".24"/><stop offset="1" stop-color="#a98758" stop-opacity="0"/></radialGradient>
<filter id="mGlow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>
<clipPath id="mVisorC"><path d="M462 240Q470 222 500 217Q560 208 612 213Q640 216 646 238Q657 278 651 318Q646 345 618 352Q560 364 498 357Q462 352 453 322Q444 278 462 240Z"/></clipPath>
<clipPath id="mTorsoC"><path id="mTorso" d="M456 410Q428 440 424 492Q422 540 436 572Q534 588 636 572Q652 536 648 486Q643 436 612 408Q534 390 456 410Z"/></clipPath>
<clipPath id="mHeadC"><path id="mHead" d="M392 296Q388 234 436 196Q486 164 548 166Q616 170 650 214Q678 254 668 306Q656 356 604 378Q548 398 480 388Q400 372 392 296Z"/></clipPath>
</defs>"""

_SHADOW = '<ellipse class="m-shadow" cx="531" cy="760" rx="196" ry="30" fill="url(#mShadow)"/>'
_PACK = f"""<g class="m-pack"><path d="M590 380Q600 366 640 370Q692 372 696 404L700 548Q700 582 652 586L612 584Z" fill="url(#mPack)" {_LINE}/>
<path d="M640 372Q672 384 674 420L676 580" {_THIN}/><path d="M606 392Q640 384 662 398" fill="none" stroke="#79aee4" stroke-width="5" stroke-linecap="round" opacity=".7"/>
<path d="M660 494Q660 486 670 486L700 488Q712 490 712 500L711 548Q710 560 698 561L674 561Q662 560 662 550Z" fill="url(#mCap)" {_LINE}/><path d="M660 500Q662 524 686 526Q710 526 712 504" fill="#b98848" stroke="#132a4c" stroke-width="4.5" stroke-linejoin="round"/><circle cx="694" cy="515" r="5" fill="#ffd98c" stroke="#132a4c" stroke-width="3"/></g>"""


def _boot(x: int, flip: bool) -> str:
    t = f"translate({x} 0)" + (" scale(-1 1)" if flip else "")
    return f'''<g transform="{t}"><path d="M-14 594L-12 646L22 646L26 594Z" fill="url(#mTubeV)" {_LINE}/><path d="M-12 612H25M-12 627H24" {_THIN}/>
<path d="M-34 660Q-32 650 -20 650L24 648Q34 648 36 660L46 742Q48 762 30 764L-52 768Q-76 768 -74 748Q-70 716 -46 708Q-38 690 -34 660Z" fill="url(#mBoot)" {_LINE}/>
<path d="M-74 746Q-20 752 46 738Q50 762 30 764L-52 768Q-76 768 -74 746Z" fill="url(#mBlue)" {_LINE}/><path d="M-46 708Q-8 700 10 744" fill="none" stroke="#132a4c" stroke-width="4.5" stroke-linecap="round"/>
<path d="M-24 664Q-26 686 -30 700" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/><path d="M-58 730Q-50 718 -34 716" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>
<ellipse cx="30" cy="716" rx="7" ry="12" fill="url(#mBlue)" stroke="#132a4c" stroke-width="3.5"/><circle cx="2" cy="648" r="17" fill="url(#mBlue)" {_LINE}/><ellipse cx="-4" cy="642" rx="5" ry="3.6" fill="#fff" opacity=".75"/></g>'''


_LEGS = _boot(470, False) + _boot(600, True)

_TORSO = f"""<path d="M438 566Q446 612 492 624Q534 634 578 624Q626 610 634 566Z" fill="url(#mWhite)" {_LINE}/><path d="M470 590Q534 606 600 590" {_SEAM}/>{_rivets((462, 584), (608, 584))}
<use href="#mTorso" fill="url(#mWhite)" {_LINE}/>
<g clip-path="url(#mTorsoC)"><path d="M652 400Q612 480 640 590L700 590L700 400Z" fill="#7d90ac" opacity=".34"/><path d="M430 556Q534 580 648 556" {_SEAM}/><path d="M534 556V600M534 398V444" {_SEAM}/><path d="M446 452Q438 490 442 530" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round"/></g>{_rivets((452, 546), (590, 540), (612, 530), (596, 520))}
<path d="M446 410Q424 440 422 494L440 496Q442 446 468 408Z" fill="url(#mStrap)" {_LINE}/>
<path d="M598 402Q584 436 594 478Q606 520 640 548L652 530Q622 496 620 462Q616 428 626 412Z" fill="url(#mStrap)" {_LINE}/><path d="M607 418Q600 446 608 472" fill="none" stroke="#ffb3a2" stroke-width="4" stroke-linecap="round" opacity=".8"/>
<path d="M476 410Q480 394 534 392Q588 394 592 410Q586 430 534 431Q482 430 476 410Z" fill="url(#mBlue)" {_LINE}/><path d="M500 384V404Q534 414 568 404V384Z" fill="url(#mTube)" {_LINE}/>
<g class="m-compass"><circle cx="514" cy="502" r="53" fill="url(#mGold)" {_LINE}/><circle cx="514" cy="502" r="41" fill="url(#mFace)" stroke="#132a4c" stroke-width="3.6"/>
<path d="M514 466V474M514 530V538M478 502H486M542 502H550" stroke="#132a4c" stroke-width="3.4" stroke-linecap="round"/><path d="M477 478A44 44 0 0 1 500 460" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".85"/>
<g class="m-needle"><path d="M541 475L520.5 508.500L507.500 495.500Z" fill="url(#mRed)" stroke="#132a4c" stroke-width="3" stroke-linejoin="round"/><path d="M487 529L507.500 495.500L520.500 508.500Z" fill="url(#mBlue)" stroke="#132a4c" stroke-width="3" stroke-linejoin="round"/></g><circle cx="514" cy="502" r="5" fill="#ffe2a6" stroke="#132a4c" stroke-width="2.6"/></g>"""


def _flag(cls: str, x: int, y: int, col: str) -> str:
    return f'<g class="m-flag {cls}"><path d="M{x} {y}V{y - 44}" stroke="#132a4c" stroke-width="4" stroke-linecap="round"/><path d="M{x + 1} {y - 44}L{x + 29} {y - 40}L{x + 21} {y - 31}L{x + 29} {y - 21}L{x + 1} {y - 20}Z" fill="{col}" stroke="#132a4c" stroke-width="3" stroke-linejoin="round"/><circle cx="{x}" cy="{y}" r="7.500" fill="url(#mRed)" stroke="#132a4c" stroke-width="2.6"/></g>'


_CLIP = (
    f"""<g class="m-clip"><g transform="rotate(-11 330 512)"><rect x="252" y="414" width="156" height="204" rx="15" fill="url(#mWood)" {_LINE}/><path d="M262 428V600" stroke="#e8bd8c" stroke-width="4" stroke-linecap="round" opacity=".7"/>
<rect x="268" y="436" width="124" height="166" rx="4" fill="url(#mPaper)" stroke="#132a4c" stroke-width="3.6"/>
<path class="m-route" pathLength="100" d="M286 496Q318 484 352 508Q366 520 330 532Q290 548 298 566Q306 584 352 580" fill="none" stroke="#7fa6c4" stroke-width="5" stroke-linecap="round"/><circle cx="298" cy="566" r="7" fill="#8fb6d2"/>
{_flag("f1", 286, 496, "url(#mBlue)")}{_flag("f2", 352, 508, "url(#mRed)")}{_flag("f3", 352, 580, "url(#mRed)")}
<path d="M296 438V424Q296 418 304 418H314Q314 398 330 398Q346 398 346 418H356Q364 418 364 424V438Z" fill="url(#mTube)" {_LINE}/><circle cx="330" cy="412" r="4.500" fill="#132a4c"/><path d="M304 427H352" stroke="#e8eef5" stroke-width="3.6" stroke-linecap="round"/></g>
<g class="m-grip">"""
    + "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="19" rx="9.500" fill="url(#mTube)" stroke="#132a4c" stroke-width="5" transform="rotate(-10 {x} {y})"/>'
        for x, y, w in ((238, 512, 34), (235, 530, 41), (240, 548, 38), (248, 565, 32))
    )
    + "</g></g>"
)
_ARMBACK = f'<g class="m-armback"><path d="M426 450Q410 462 404 486L424 494L440 470Z" fill="url(#mTube)" {_LINE}/><circle cx="424" cy="452" r="19" fill="url(#mBlue)" {_LINE}/></g>'

_HAND = f"""<path d="M-4 -19Q8 -27 30 -24L44 -14Q50 6 42 22Q24 32 2 24Q-8 4 -4 -19Z" fill="url(#mTube)" {_LINE}/>
<path d="M22 -25H78Q92 -25 92 -15.500Q92 -6 78 -6H22Q12 -14 22 -25Z" fill="url(#mTube)" {_LINE}/><path d="M50 -24Q46 -15 50 -7M70 -24Q66 -15 70 -7" {_THIN}/><path d="M30 -20H44M56 -20H64" stroke="#eef3f8" stroke-width="3.2" stroke-linecap="round"/>
<rect x="24" y="-7" width="32" height="16" rx="8" fill="url(#mTube)" stroke="#132a4c" stroke-width="4.600"/><rect x="22" y="7" width="31" height="15" rx="7.500" fill="url(#mTube)" stroke="#132a4c" stroke-width="4.600"/><rect x="18" y="19" width="27" height="13" rx="6.500" fill="url(#mTube)" stroke="#132a4c" stroke-width="4.600"/>
<path d="M4 -10Q20 -10 34 -1Q38 7 28 9Q12 6 2 8Z" fill="url(#mBlue)" stroke="#132a4c" stroke-width="4.600" stroke-linejoin="round"/>"""


def _arm(cls: str) -> str:
    return f"""<g class="m-up {cls}-up"><path d="M8 -15H60V15H8Z" fill="url(#mTube)" {_LINE}/><path d="M26 -15Q31 0 26 15M42 -15Q47 0 42 15" {_THIN}/>
<g transform="translate(58 0)"><g class="m-fore {cls}-fore"><path d="M-6 -17Q-12 0 -6 17Q36 31 82 29Q92 0 82 -29Q36 -30 -6 -17Z" fill="url(#mArm)" {_LINE}/><path d="M4 -12Q36 -22 66 -21" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/><path d="M52 -27Q60 0 52 29" {_SEAM}/>{_rivets((18, 12), (40, 18))}
<ellipse cx="83" cy="0" rx="11" ry="29" fill="url(#mBlue)" {_LINE}/><g transform="translate(90 0)"><g class="m-hand {cls}-hand">{_HAND}</g></g></g></g></g>"""


_SHOULDER = f'<circle cx="634" cy="448" r="31" fill="url(#mBlue)" {_LINE}/><ellipse cx="623" cy="436" rx="9" ry="6" fill="#fff" opacity=".7"/>'
_KNUCKLE = 'stroke="#132a4c" stroke-width="5.200" stroke-linejoin="round"'
_FRONT = f"""<g transform="translate(704 462)"><g class="m-front"><path d="M-66 -34Q-30 -52 0 -46L6 34Q-36 44 -62 6Z" fill="url(#mArm)" {_LINE}/><circle cx="0" cy="-6" r="44" fill="url(#mWhite)" {_LINE}/><path d="M-34 -18Q-26 -38 -6 -42" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/><ellipse cx="4" cy="0" rx="37" ry="36" fill="url(#mBlue)" {_LINE}/>
<g transform="translate(6 20)"><path d="M-36 -10Q-38 -30 -18 -33L26 -33Q47 -32 48 -12V30Q46 52 24 53H-10Q-36 52 -37 28Z" fill="url(#mTube)" {_LINE}/>
<rect x="8" y="-22" width="44" height="23" rx="11.500" fill="url(#mTube)" {_KNUCKLE}/><rect x="8" y="1" width="43" height="22" rx="11" fill="url(#mTube)" {_KNUCKLE}/><rect x="4" y="23" width="39" height="20" rx="10" fill="url(#mTube)" {_KNUCKLE}/><path d="M24 -14H38M24 8H37M19 29H30" stroke="#eef3f8" stroke-width="3.500" stroke-linecap="round"/>
<path d="M-40 26Q-34 8 -14 13L10 20Q22 26 16 36Q9 44 -8 39Q-20 46 -36 44Z" fill="url(#mTube)" {_KNUCKLE}/><path d="M-26 22Q-18 18 -8 21" fill="none" stroke="#eef3f8" stroke-width="3.500" stroke-linecap="round"/>
<path d="M-44 -18Q-46 -52 -14 -54Q18 -52 16 -16Q12 10 -14 12Q-40 10 -44 -18Z" fill="url(#mTube)" {_LINE}/><circle cx="-15" cy="-25" r="25" fill="#c6d1de" stroke="#132a4c" stroke-width="4"/><circle cx="-17" cy="-28" r="17" fill="#e3eaf2"/><ellipse cx="-23" cy="-36" rx="8" ry="6" fill="#fff"/></g></g></g>"""

#: The head alone: also the picture on the larger icons (``tools/lodestar/build_icon.py``).
HEAD = f"""<g class="m-head"><g class="m-antR"><path d="M654 238L650 166H660L668 240Z" fill="url(#mTubeV)" stroke="#132a4c" stroke-width="5" stroke-linejoin="round"/><circle cx="655" cy="152" r="15" fill="url(#mRed)" {_LINE}/><ellipse cx="650" cy="146" rx="4.500" ry="3.500" fill="#fff" opacity=".85"/></g>
<path d="M656 238Q690 238 690 284Q690 326 658 328Z" fill="url(#mBlue)" {_LINE}/>
<g class="m-antL"><path d="M380 256L366 190L376 187L394 252Z" fill="url(#mTubeV)" stroke="#132a4c" stroke-width="5" stroke-linejoin="round"/><circle cx="367" cy="175" r="15" fill="url(#mRed)" {_LINE}/><ellipse cx="362" cy="169" rx="4.500" ry="3.500" fill="#fff" opacity=".85"/></g>
<use href="#mHead" fill="url(#mWhite)" {_LINE}/>
<g clip-path="url(#mHeadC)"><path d="M668 220Q672 330 560 392L700 400L700 220Z" fill="#7d90ac" opacity=".3"/><path d="M392 298H440M492 160Q480 186 486 214M600 168Q622 190 624 214" {_SEAM}/><path d="M412 262Q422 222 456 202" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round"/><path d="M470 376Q540 388 598 370" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".8"/></g>
<path d="M396 252Q420 254 418 302Q414 350 392 350Q370 348 368 302Q370 254 396 252Z" fill="url(#mBlue)" {_LINE}/><ellipse cx="380" cy="302" rx="18" ry="35" fill="url(#mRed)" {_LINE}/><path d="M373 282Q369 296 371 310" fill="none" stroke="#ffc9bb" stroke-width="5" stroke-linecap="round"/>
<path d="M462 240Q470 222 500 217Q560 208 612 213Q640 216 646 238Q657 278 651 318Q646 345 618 352Q560 364 498 357Q462 352 453 322Q444 278 462 240Z" fill="url(#mVisor)" {_LINE}/>
<g clip-path="url(#mVisorC)"><path d="M470 210L520 210L462 340L440 340Z" fill="#9fd2f0" opacity=".13"/><path d="M536 208L552 208L494 360L476 360Z" fill="#9fd2f0" opacity=".09"/>
<g class="m-look"><g filter="url(#mGlow)" opacity=".55"><ellipse cx="508" cy="282" rx="20" ry="28" fill="#5fdbe6"/><ellipse cx="608" cy="274" rx="19" ry="27" fill="#5fdbe6"/></g>
<g class="m-eye"><ellipse cx="508" cy="282" rx="20" ry="28" fill="url(#mEye)"/><ellipse cx="501" cy="271" rx="6.500" ry="8" fill="#fff"/></g><g class="m-eye m-eyeR"><ellipse cx="608" cy="274" rx="19" ry="27" fill="url(#mEye)"/><ellipse cx="601" cy="264" rx="6" ry="7.500" fill="#fff"/></g>
<path class="m-smile" d="M534 316Q562 321 588 312Q584 338 562 338Q540 338 534 316Z" fill="url(#mEye)"/></g></g><path d="M478 230Q540 216 606 222" fill="none" stroke="#cfeaff" stroke-width="4" stroke-linecap="round" opacity=".45"/>
<g class="m-cap"><path d="M410 206Q402 150 440 116Q476 88 520 94Q576 100 598 148L600 160Q540 150 480 176Q440 192 410 206Z" fill="url(#mCap)" {_LINE}/><path d="M468 100Q470 90 484 89Q497 90 497 97" fill="#b98848" {_LINE}/><path d="M480 96Q440 130 440 192M482 95Q528 112 540 160" {_THIN}/><path d="M424 166Q432 138 452 122" fill="none" stroke="#f6dcb2" stroke-width="7" stroke-linecap="round" opacity=".75"/><circle cx="430" cy="160" r="4" fill="#7e5a2b" stroke="#132a4c" stroke-width="2"/>
<path d="M411 206Q440 180 484 162Q540 142 596 146L599 162Q540 158 488 178Q446 194 414 214Z" fill="url(#mBlue)" stroke="#132a4c" stroke-width="5" stroke-linejoin="round"/>
<path d="M436 200Q470 170 530 156Q592 144 628 154Q644 162 636 174Q628 182 606 176Q560 166 512 180Q470 194 446 206Q432 210 436 200Z" fill="url(#mBrim)" {_LINE}/><path d="M462 186Q520 160 598 160" fill="none" stroke="#fbe6c4" stroke-width="4.500" stroke-linecap="round" opacity=".8"/></g></g>"""

_ROBOT = f"""<g class="m-hop">{_PACK}<g class="m-legs">{_LEGS}</g><g class="m-bob">{_ARMBACK}{_TORSO}{HEAD}{_CLIP}
<g class="m-poseC"><g transform="translate(634 448)">{_arm("c")}</g></g><g class="m-poseA"><g transform="translate(634 448) scale(-1 1)">{_arm("a")}</g></g>{_SHOULDER}<g class="m-poseB">{_FRONT}</g></g></g>"""


def figure() -> str:
    """Marco, whole: the picture the launch page shows (its style sheet moves him). Once a page."""
    return (
        '<svg class="marco" viewBox="205 70 670 735" aria-hidden="true" focusable="false">'
        f"{DEFS}{_SHADOW}{_ROBOT}</svg>"
    )


#: His head on a rounded square, for small places. No ids, so it may stand beside the figure.
_BADGE = """<svg class="marco-mark" aria-hidden="true" focusable="false" viewBox="0 0 32 32"><rect x=".7" y=".7" width="30.600" height="30.600" rx="7" fill="#f5b040" stroke="#132a4c" stroke-width="1.400"/>
<path d="M4 19Q4 9.500 16 9.500Q28 9.500 28 19Q28 28 16 28Q4 28 4 19Z" fill="#fff" stroke="#132a4c" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.800"/><path d="M4.500 14Q4.500 4 15 4Q24.500 4 25.500 10.500L28.500 12Q29.500 14 27 14Q17 10.500 4.500 15.500Z" fill="#b9823f" stroke="#132a4c" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.700"/>
<rect x="7" y="15.200" width="18" height="9.600" rx="4.600" fill="#0c2036"/><ellipse cx="12.200" cy="19.800" rx="2.100" ry="2.800" fill="#7ff0f7"/><ellipse cx="19.800" cy="19.800" rx="2.100" ry="2.800" fill="#7ff0f7"/></svg>"""


def head() -> str:
    """Marco's head alone: the mark in the studio's header, and the icon's small sizes."""
    return _BADGE


def silhouette() -> str:
    """The same small head in ONE colour, the text's own: for the page shown after Quit, which has
    no style sheet left and no colour of its own (the design system's no-hex rule)."""
    return (
        '<svg viewBox="2 2 29 27.500" width="36" height="34" aria-hidden="true" focusable="false" '
        'fill="currentColor"><path fill-rule="evenodd" d="M4 19Q4 16.600 4.700 15.200Q17 10.300 27.400 '
        "14.900Q28 16.500 28 19Q28 28 16 28Q4 28 4 19ZM11.600 15.800Q7 15.800 7 20Q7 24.800 11.600 "
        '24.800H20.400Q25 24.800 25 20Q25 15.800 20.400 15.800Z"/><path d="M4.500 13.800Q4.500 4 15 4Q24.500 '
        '4 25.500 10.500L28.500 12Q29.500 14 27 13.700Q17 9.500 4.500 13.800Z"/>'
        '<ellipse cx="12.200" cy="20.300" rx="2.100" ry="2.800"/>'
        '<ellipse cx="19.800" cy="20.300" rx="2.100" ry="2.800"/></svg>'
    )


def wordmark() -> str:
    """The name as the operator's picture writes it, a word made of strokes, so no font is needed.
    The letters take the text's colour, so each view paints them."""
    return """<svg class="marco-word" viewBox="270 826 488 134" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="27" stroke-linecap="round" stroke-linejoin="round">
<path d="M292 938V848L337.500 906L383 848V938"/><circle cx="447" cy="904" r="33.500"/><path d="M481 887V938"/><path d="M523 938V871M523 902Q526 872 558 872"/><path d="M648 881A33.500 33.500 0 1 0 648 927"/><circle cx="707" cy="904" r="33.500"/></g>
<g stroke="#ee4b36" fill="#ee4b36" stroke-width="5.500" stroke-linecap="round"><path d="M619 904H651M685 904H706"/><circle cx="618" cy="904" r="6"/><circle cx="706" cy="904" r="6"/></g></svg>"""
