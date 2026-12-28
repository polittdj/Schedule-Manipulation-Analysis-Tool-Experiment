"""Marco's launch page — the front door the program opens on (ADR-0541; rebuilt to the
"Console" design handoff by ADR-0543, LODESTAR 2.0).

**Marco himself has the right-hand column (ADR-0597, the operator's asks of 2026-12-28):** as the
page opens he taps the plan on his clipboard and then points at the reader, nine seconds, once;
then he breathes and blinks. Pressing him plays it again, and the small **Pause** under him stops
all of it. ``prefers-reduced-motion``, or scripting off (no Pause then), shows the last pose, still.

Two columns on the graticule. On the left: the name, a hero that cycles through the program's three
stories every 6.5 s, **Show me the way** (a six-stage transit — PRE-FLIGHT to STUDIO OPEN — that
ends on a welcome panel handing the operator to either page), **Skip to the studio**, the "go
straight to the studio next time" opt-out, and three real facts: the lists aboard, the data date,
the stage. On the right: Marco. Under both: the six stages, and the sentence that matters most —
nothing leaves this computer, and there is no AI.

The v1 page borrowed Polaris²'s boot screen (its particle field and its Boot Audio Hum), and
LODESTAR 2.0 put the list→slide animation there, which the operator took off again (it still
teaches on the studio's empty page). There is no sound; the page loads nothing of Polaris²'s but
ONE file, ``/static/printguard.js`` (lane P, R-100 Q3: the rule
that says whether a browser can mark every printed sheet, served unchanged). The opt-out has a
key of its own since ADR-0597 (``marco-launch-skip``, read by ``static/lodestar_launch.js`` before the
page paints): a LODESTAR opt-out was a choice about another page, so Marco is seen once at least.

§7a's rules hold: the compliance chrome is not optional off the shell (the marking bars top and
bottom, the handling drawer, the credit); no invented number (an empty studio shows an em dash);
reduced motion is a still frame. Std-lib only, so ``LODESTAR.pyz`` carries it verbatim.
"""

from __future__ import annotations

import datetime as dt

from schedule_forensics.web.htmlkit import _e
from schedule_forensics.web.lodestar_icons import icon, sprite
from schedule_forensics.web.lodestar_marco import figure, wordmark
from schedule_forensics.web.lodestar_shell import (
    NAME,
    TAGLINE,
    VERSION,
    compliance_drawer,
    credit_html,
    json_block,
    mark_bar,
    print_guard,
)
from schedule_forensics.web.onepager_common import OnePagerSession

#: The design system's em dash for "the session cannot supply this" — the literal character.
_NONE = "—"

#: LODESTAR's hero copy, ``(kicker, headline, sub)`` — the design handoff's, and since LODESTAR
#: 2.5 its own invitation of a schedule beside the Excel list (CONTRACT G32).
HEROES: tuple[tuple[str, str, str], ...] = (
    (
        "01 — MARCO · ONE-PAGER STUDIO",
        "One\u00a0list. One\u00a0slide. One\u00a0guide\u00a0to lead\u00a0the\u00a0way.",
        "Drop a plain Excel list — or a .mpp or MS Project XML schedule — and get the one-slide "
        "swimlane timeline a review board reads in a minute — and a PowerPoint of the same slide, "
        "built from native, editable shapes. "
        "Nothing you load leaves this computer, and there is no AI in it.",
    ),
    (
        "02 — PRIOR AND CURRENT · WHAT MOVED",
        "Two lists, and the distance between them.",
        "Compare lays last month's list or schedule under this month's on one slide: what "
        "slipped, what pulled in, what is new and what was removed — every move in calendar "
        "days, every decision the page made named, by row or by Unique ID.",
    ),
    (
        "03 — YOUR LOGIC · YOUR ARROWS",
        "Draw only the logic you mean.",
        "Pick two items and add the link — Finish-to-Start, Start-to-Start, Finish-to-Finish or "
        "Start-to-Finish. Only the links you add are drawn, every one fitted on the slide, and "
        "each carried into PowerPoint as an arrow.",
    ),
)

#: The transit's stage words — labels, never measurements (§7a): a lodestar's, not a rocket's.
STAGES: tuple[str, ...] = (
    "PRE-FLIGHT",
    "STAR FIX",
    "BEARING SET",
    "COURSE LAID",
    "ON STATION",
    "STUDIO OPEN",
)

#: The welcome panel's quick actions, ``(kicker, title, sub, route)`` — each a route that EXISTS.
QUICK_ACTIONS: tuple[tuple[str, str, str, str], ...] = (
    (
        "TIMELINE",
        "One-Pager Timeline",
        "One Excel list, or one schedule (.mpp or .xml), becomes one swimlane slide — and a "
        "PowerPoint of the same slide.",
        "/onepager",
    ),
    (
        "COMPARE",
        "One-Pager Compare",
        "A prior and a current list — or schedule — on one slide: what slipped, pulled in, is "
        "new or is gone.",
        "/onepager-compare",
    ),
)

#: Where the studio opens: the Timeline page (the skip, the Escape key and the "go straight to
#: the studio next time" opt-out all land here).
HOME = "/onepager"
#: The hero's dwell, and one transit stage's, in milliseconds (the design's figures).
HERO_MS, STAGE_MS = 6500, 650


def facts(st: OnePagerSession) -> tuple[int, int]:
    """``(lists aboard, items aboard)`` — the Timeline list and the Compare page's two, counted
    from what the session holds; no layout is computed."""
    docs = [d for d in (st.onepager, st.onepager_prior, st.onepager_current) if d is not None]
    return len(docs), sum(len(d.items) for d in docs)


def _quick(action: tuple[str, str, str, str]) -> str:
    kicker, title, sub, route = action
    return (
        f'<a class=ls-quick href="{_e(route)}"><span class=ls-quick-k>{_e(kicker)}</span>'
        f"<span class=ls-quick-t>{_e(title)}</span><span class=ls-quick-s>{_e(sub)}</span></a>"
    )


def lodestar_launch_html(
    st: OnePagerSession,
    *,
    unclassified: bool,
    today: dt.date,
    chosen: bool,
    pages: tuple[tuple[str, dt.date, str], ...] = (),
) -> str:
    """The whole launch document. ``today`` is the data date in force (the operator's when
    ``chosen``, else the Timeline's default) — the second tile, a real session fact; ``pages``
    (DD) names each LOADED page's data date and its basis, so the tile can say when a page starts
    at its schedule's status date."""
    lists, items = facts(st)
    aboard = (
        f"{lists} list{'s' if lists != 1 else ''} · {items:,} item{'s' if items != 1 else ''}"
        if lists
        else f"{_NONE} nothing aboard"
    )
    dd = f"{today.isoformat()} · {'set by you' if chosen else 'computer date'}"
    # DD W9 (R-88 L4): with nothing typed each LOADED page starts at its own schedule's status
    # date — ``pages`` is (name, data date, basis) per loaded page; the tile says which
    if not chosen and any(basis == "status" for _n, _d, basis in pages):
        dates = {d for _n, d, _b in pages}
        if len(dates) == 1 and all(basis == "status" for _n, _d, basis in pages):
            dd = f"{next(iter(dates)).isoformat()} · file status date"
        else:
            dd = " · ".join(f"{name} {d.isoformat()}" for name, d, _b in pages)
    welcome = (
        "Every list you have loaded is parsed and waiting."
        if lists
        else "No list aboard yet — the studio is ready when you are."
    )
    k0, h0, s0 = HEROES[0]
    dots = "".join(
        f'<button type=button class=ls-hero-dot data-ls-hero="{i}" title="{_e(h)}" '
        f'aria-label="{_e(h)}" aria-pressed={"true" if i == 0 else "false"}></button>'
        for i, (_k, h, _s) in enumerate(HEROES)
    )
    stages = "".join(
        f'<div class="ls-stage{" is-active" if i == 0 else ""}" data-ls-stage="{i}">'
        f"<div class=ls-stage-bar></div><div class=ls-stage-label>0{i + 1} {_e(s)}</div></div>"
        for i, s in enumerate(STAGES)
    )
    boot = json_block(
        "lsBoot",
        {
            "home": HOME,
            "stages": list(STAGES),
            "heroes": [{"k": k, "h": h, "s": s} for k, h, s in HEROES],
            "heroMs": HERO_MS,
            "stageMs": STAGE_MS,
        },
    )
    return f"""<!doctype html><html lang=en translate="no" class=no-js data-theme=bright><head><meta charset=utf-8>
<meta name="google" content="notranslate"><meta name=viewport content="width=device-width,initial-scale=1">
<title>Launch — {NAME}</title>
<link rel=icon href="/static/lodestar.ico">
<script src="/static/printguard.js"></script>
<script src="/static/lodestar_view.js"></script>
{boot}
<script src="/static/lodestar_launch.js"></script>
<link rel=stylesheet href="/static/lodestar_tokens.css"><link rel=stylesheet href="/static/lodestar_studio.css">
<link rel=stylesheet href="/static/lodestar_launch.css">
</head><body class="ls-app ls-launch lodestar-boot">{sprite()}
<div class=ls-root>
{mark_bar(unclassified, "top")}
<div class=ls-launch-main>
<div class=ls-launch-top>
<span class=boot-version data-no-i18n title="The version of this program — what Marco --version reports">{_e(NAME)} {_e(VERSION)}</span>
<span class=ls-launch-drawer>{compliance_drawer()}</span>
<span class="ls-credit-who ls-boot-credit">{credit_html()}</span>
</div>
<div class=ls-launch-grid>
<div class=ls-launch-left>
<div class=ls-launch-brand role=img aria-label="{_e(NAME)} — {_e(TAGLINE)}">
<span class=ls-launch-name>{wordmark()}</span>
<span class=ls-launch-tagline>{_e(TAGLINE)}</span>
</div>
<div class=ls-hero id=lsHero>
<div class=ls-hero-k id=lsHeroK>{_e(k0)}</div>
<h1 class=ls-hero-h id=lsHeroH>{_e(h0)}</h1>
<p class=ls-hero-s id=lsHeroS>{_e(s0)}</p>
<div class="ls-hero-dots ls-js-only">{dots}</div>
</div>
<div class=ls-welcome id=lsWelcome hidden>
<div class=ls-welcome-status><span class="ls-dot ls-dot-pass"></span>STUDIO OPEN</div>
<h1 class=ls-hero-h>Welcome to the studio.</h1>
<p class=ls-welcome-lede>{_e(welcome)}</p>
<div class=ls-quicks>{"".join(_quick(a) for a in QUICK_ACTIONS)}</div>
<div><a class="aismat-btn aismat-btn--primary aismat-btn--lg" href="{HOME}" id=lsEnter><span>Open the studio</span>{icon("arrow-right", 18)}</a></div>
</div>
<div class=ls-launch-actions id=lsActions>
<button type=button class="aismat-btn aismat-btn--primary aismat-btn--lg ls-js-only" id=lsStarFix>{icon("compass", 18)}<span>Show me the way</span></button>
<a class="aismat-btn aismat-btn--ghost aismat-btn--lg" href="{HOME}" id=lsSkip><span>Skip to the studio</span></a>
</div>
<label class="aismat-check ls-js-only" id=lsNeverWrap><input type=checkbox class=aismat-check__input id=lsNever><span class=aismat-check__box>{icon("check", 13)}</span><span>Go straight to the studio next time</span></label>
<div class=ls-tel>
<div class=ls-tel-cell><div class=ls-tel-k>LISTS ABOARD</div><div class=ls-tel-v>{_e(aboard)}</div></div>
<div class=ls-tel-cell><div class=ls-tel-k>DATA DATE</div><div class=ls-tel-v>{_e(dd)}</div></div>
<div class=ls-tel-cell><div class=ls-tel-k>SEQUENCE</div><div class="ls-tel-v is-gold" id=lsSeq>{_e(STAGES[0])}</div></div>
</div>
</div>
<div class=ls-launch-right>
<div class=ls-marco-box id=lsMarcoBox>
<button type=button class="ls-marco is-on" id=lsMarco disabled aria-label="Marco the robot points at the plan on his clipboard, then at you.">{figure()}</button>
<div class="ls-marco-bar ls-js-only"><span>Click Marco to play it again</span>
<button type=button class="aismat-btn aismat-btn--secondary aismat-btn--sm" id=lsMarcoPause title="Stop Marco moving"><span class=ls-marco-stop>{icon("pause", 12)}Pause</span><span class=ls-marco-go>{icon("play", 12)}Play</span></button></div>
</div>
</div>
</div>
<div class=ls-launch-under>
<div class=ls-stages>{stages}</div>
<div class=ls-launch-foot>NOTHING LEAVES THIS COMPUTER · NO AI</div>
</div>
<div class="ls-launch-credit ls-credit-who">{credit_html()}</div>
</div>
{mark_bar(unclassified, "bottom")}
</div>
{print_guard(unclassified)}
</body></html>"""
