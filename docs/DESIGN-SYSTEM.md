# Schedule Forensics — Design System & Theme Rulebook (Mission Ops)

> Adopted from the operator's Mission Ops design handoff (ADR-0195). Every session that
> touches the web UI must follow it, the same way HANDOFF.md governs build state. The
> interactive reference is the operator-held prototype (`Mission Ops Redesign v2.dc.html`
> in the design handoff bundle — not committed; ask the operator when pixel truth is
> needed); when this doc and the prototype disagree, the prototype wins. Integration is
> phased (ADR-0195): **tokens (done) → global chrome (done) → page shells, one per PR (done —
> all 12 chapters shelled, through ADR-0210) → new analytics panels (in progress)**. Never
> big-bang.

## 0. The two design laws
1. **Nothing styles itself.** Every color, font, radius, and shadow comes from a CSS
   custom property in `sf-themes.css`. A hex value in page markup is a build failure
   (exceptions: the fixed CUI marking colors and the risk-heat band colors).
2. **Every visual is an instrument.** A chart without a takeaway headline, a labeled
   data-date line, a legend, and the Data/Excel/Enlarge toolbar is not done.

## 1. Tokens (names as used in the repo's base.css)
Themes: `console` (default dark) · `daylight` (light) · `apollo` (CRT) · `jarvis` (HUD),
set as `html[data-theme=…]`, chosen via the header View dropdown, persisted in
localStorage (`sf-theme`; theme.js migrates legacy `light`→daylight, `dark`→console).
The #themeToggle button maps daylight ↔ the last dark theme (`sf-theme-dark`).

Semantic roles (never repurpose):
- `--accent` — interaction + "current/planned" series. NEVER for warnings.
- `--ok` / `--warn` / `--bad` — pass / caution / fail·critical. Same meaning in every chart.
- NASA red `#FC3D21` family (`--nasa-red` / `--header-line`) — reserved: critical path,
  data-date line, alarm verdicts. Not decoration.
- `--muted` — secondary text, completed work, baseline series.
- `--panel` on `--bg`; hairlines `--line`; chart canvas gets the dotted reading grid
  (`--grid-dot`, 22px pitch).
- Header chrome reads `--header-bg` / `--header-ink` / `--header-muted` /
  `--header-line` / `--header-shadow` (wired in base.css; per-view values in
  sf-themes.css; base.css `:root` keeps the classic blue banner as the no-JS fallback).

Type (vendor locally for air-gap — NOT yet done; system stacks in use):
- UI: Barlow (400/600/700) · Display/headers: Barlow Semi Condensed 700
- Data, numbers, labels, citations: IBM Plex Mono (tabular numerals)
- Base size 11px (operator compact standard); header UI-scale control multiplies it.
  Floors: 8px mono labels, never smaller.
- Apollo theme: everything mono + uppercase + 0 radius (handled by tokens, don't hand-style).

## 2. Page anatomy (every report page)
```
CUI bar (top, purple) → compliance drawer → command header →
nav (left rail on dark themes / top bar on daylight) → main → CUI bar (bottom)
```
- Header: insignia (wireframe globe = AI status light). The word NASA never appears.
- Every page is a **chapter**: kicker (`CHAPTER NN · NAME`), takeaway h1 (a sentence
  with a number in it, not a label — "Six months in: 46% complete — and the margin is
  gone."), one muted context line, then panels, then a **Continue footer** (segue
  sentence + button to the next chapter). Nav shows chapter numbers + story-progress
  dots + the current chapter's one-line takeaway.
- Story spine (three acts / twelve chapters, per the v2 prototype): 00 Import →
  Mission Control (overview) → Act I · Situation: 01 Where we stand · 02 Can we trust
  the plan? → Act II · Diagnosis: 03 What drives the date · 04 How stable is the path ·
  05 How it moved · 06 Work piling up · 07 How we execute · 08 Who is overloaded →
  Act III · Outlook: 09 Where it lands · 10 What changed · 11 What could go wrong ·
  12 The briefing.
- Off-spine rails (ADR-0425, per the v2 prototype): pages outside the story sit in one
  of **four** named nav groups — **Forensics** (Schedule Integrity), **Library** (Metric
  Workbench, One-Pager Timeline, WBS Rollup, Schedule ID Card, EVM), **Control** (Margin Dashboard,
  Standards & Execution, Assessment Scorecards) and **Setup** (Groups & Filters, AI
  Settings, Metric Dictionary). New pages must be given a place in the narrative, or a
  rail — and a rail is chosen by what the page *is*, not by what is convenient: an
  analysis surface never lands in Setup.
- Rail membership is nav **placement only**. A page's chapter comes from its `_page`
  title / explicit `chapter=`, never from where its link renders, so a page may sit on a
  rail and still be a chapter drill (`/integrity` is a Chapter-02 page on the Forensics
  rail). Off-spine membership is **declared** in `_OFF_SPINE`, never inferred from a
  label — a rail omitted from that set silently joins the Continue segue and the progress
  dashes.
- A rail entry whose route cannot resolve yet (`@wbs` / `@card` with nothing loaded) is
  **skipped, not rendered pointing at `/`** — the same rule ADR-0255 gives the role
  Start-here cards. Never ship a nav entry for a screen that does not exist.

## 3. Panel anatomy
Head: `h2` (12px display, uppercase) + one-line muted description ("what am I looking
at") + right-aligned toolbar. Body: content. Foot: legend / source line (mono, muted).

**Toolbar contract — every data visual ships all three:**
- `▦ DATA` — toggles the underlying table inline (the accessibility table, made visible)
- `⤓ EXCEL` — exports that visual's data (server: existing xlsx/csv endpoints)
- `⛶ ENLARGE` — the panel grows. **Two layouts, one glyph (ADR-0305):** a `.mosaic .tile` panel
  spans the wall in place (`grid-column:1/-1` + a `74vh` chart host) and stays in the flow, so
  several may be open at once; any other panel lifts into a near-full-viewport **focus overlay**
  (`.panel.is-big:not(.tile):not(:has(.sf-tilebox))`), of which only **one** may be open at a time,
  dismissable with Escape. It is a focus view, not a magnifier: a panel taller than the overlay gets
  an internal scroller. The enlarged state is **NOT persisted** — restoring a page with a modal
  already up is worse than not restoring it.
Tables get `⤓ EXCEL` only. Options (column pickers, zoom, filters) sit left of the
toolbar as chips/selects, and persist.

## 4. Chart language (the consistency rules)
- One coordinate treatment: dotted reading grid, hairline axes, 8–9px mono tick labels.
- **One caption convention per medium (ADR-0298/0326):** SVG charts caption axes via
  `SFChartFrame.axisTitles` (`.ch-at`, corner placement); DOM visuals caption natively —
  a data table carries `<caption class="ch-atd">` via `SFGantt.tableCaption`, and a
  Gantt-family timescale carries the ONE slot row `buildTierScale` renders from the page's
  `data-ts-caption` marker. Both DOM mechanisms live in `gantt.js` — originally because it was
  the head-loaded module and every captioned table is built by a body script (ADR-0340); since
  ADR-0461 `chartframe.js` is head-loaded too (a fetch callback could outrun a post-`</main>`
  script — CI-03), so the split is now by MEDIUM, not by load order — and no other module may
  name `.ch-atd`. Same token, same case, same color voice; only the mechanism follows the medium.
- Data date: always a red vertical line labeled `DD` / `DATA DATE`, on every
  time-axis chart, no exceptions. **One mechanism (ADR-0342):** `SFGantt.dataDateLine`,
  in `gantt.js` for the same reason `tableCaption` is (one head-loaded home; since ADR-0461
  `chartframe.js` is head-loaded as well, so no page can draw before either exists). Colour
  and type come from `.ch-dd`
  (`--bad`, and the same `--sf-fs-axis-title` token the captions read); no chart may
  hand-roll a marker or hard-code its size. **"Time axis" is narrower than "ordered by
  time" and narrower than "denominated in dates"** — a *version* axis (one tick per
  loaded file) and an *outcome* axis (a distribution over a simulated finish) both carry
  dates and take no DD line, because neither has a position for one. The population is a
  derived ledger, not a list: `tests/web/test_dd_line_ledger.py`.
- Series semantics: baseline = muted dashed · current/actual = accent solid ·
  forecast = warn dashed · critical = red. Milestones are 45°-rotated squares.
- Every chart carries a one-line "how to read this" in muted text.
- Provenance: a chip reading `SOURCE: <file> · DD YYYY-MM-DD`; single-version visuals
  get a file/version picker; multi-version visuals label each series/point by version;
  target-dependent visuals show a `measured to <target>` chip.
- Chart-type fitness (the "wrong visual" fix): trends over versions → slope/line with
  labeled deltas; composition → single stacked bar with legend counts; schedule spans
  → Gantt bars with progress fill; distribution over months → columns with DD marker;
  forecasts → date ruler with a P10–P90 window band; diffs → old → new ledger rows
  with a shift column. No pies, no 3D, no dual axes.
- Numbers in charts are computed, never typed; cite source (`file · UID · task`) in
  the foot line where a claim is made.

## 5. Voice
Headlines state findings ("Five updates, five slips — and the slips aren't
shrinking."), not topics ("Trend Analysis"). Buttons are verbs. Citations are chips:
`⌖ <file> · UID <n>`. Severity words: HIGH/MED/LOW, colored by role tokens.

## 6. Compliance chrome (never restyle away)
CUI bars top+bottom on every page and every print/export; compliance drawer under the
top bar; the local-only posture messaging in the header/footer. Exports embed the
marking (see the briefing .doc pattern).

## 7. Definition of Done for any new/edited page
- [ ] Tokens only; renders correctly in all 4 themes + both densities + 90–125% scale
- [ ] Chapter kicker, takeaway h1, context line, Continue segue, nav entry with takeaway
      (the story-chrome and all 12 page shells have landed — the full spine applies)
- [ ] Every visual: legend, read-me line, ▦/⤓/⛶ toolbar, options persist — and a DD line
      via `SFGantt.dataDateLine` **if its x is a real calendar axis**; if it is a version or
      outcome axis it takes none, and either way the chart must be bucketed in
      `tests/web/test_dd_line_ledger.py`, which fails until it is (ADR-0342)
- [ ] CUI bars print; controls hidden in print (`data-noprint` / `.cf-bar` pattern)
- [ ] Keyboard focus ring visible (`--focus`); reduced-motion kills animation/timers
- [ ] No remote asset (air-gap test stays green); no calculation touched
- [ ] No engine/calculation change; every displayed number traces to the engine payload;
      missing values show `—`, never a fabricated figure
- [ ] Any sound follows the audio rule (§8): synthesized, gesture-primed, visibly controllable

## 7a. The Boot Screen (`/launch`, ADR-0426) — the one page outside the shell
The startup lightshow is the **only** route that does not render through `_page`. A boot
screen with a nav rail is a dashboard with a picture on it, so it has no nav, no chapter
kicker, no Continue segue — and therefore §7's chapter checklist does not apply to it. Four
rules do:
- **Compliance chrome is not optional off the shell.** Both CUI bars come from
  `_cui_marking(state)` and the drawer from `_compliance_drawer(state)` — the SAME functions
  `_page` uses, so the notice cannot drift. There is exactly one copy of the CUI/ITAR/EAR
  prose in the tree; if you ever need a second, you need a shared function instead.
- **Cinema does not license invented numbers.** The prototype's telemetry counts down
  "225.4 M km" and "14 pre-flight checks" with nothing behind either. §7's rule holds here
  too: the tiles read real session facts, and an unknown renders `—`, never `0`.
- **The ground is dark in every theme — the one sanctioned departure from theme-following.**
  An additive particle field adds light to a dark ground and has no light-mode equivalent
  (daylight renders as a grey smear with unreadable ink — measured, not assumed). The stage
  carries its own `--boot-*` surface tokens, declared in `launch.css`, which only this page
  loads. The themes still differentiate through `--boot-accent` / `--boot-warm`. **This is
  not a precedent for other pages**: any other screen that wants to stop following the theme
  needs its own ADR.
- **Reduced motion means STILL, not BLANK.** Compose one frame and never re-arm the loop; skip
  the transit rather than making someone wait through it. A screen that renders nothing under
  `prefers-reduced-motion` has not honored it — it has removed itself.

Any new full-bleed or animated surface answers all four before it ships.

## 7b. Two populations on one page (ADR-0420 / ADR-0427)
A page may legitimately carry more than one population — Chapter 04 pairs an ALL-VERSION
stability band with PAIR-scoped what-if ledgers, and both are correct. The rule is not
"make them agree"; it is **every panel names the population it was computed from, in its
own takeaway**. A count with no scope beside it will be read against whatever the rest of
the page is about. When two surfaces share a dataset, assert they embed it **byte for
byte** rather than that both "look right": one schedule must never yield two answers.

## 7c. Operator-drawn annotations and the Marco frame (ADR-0539)
**An annotation the operator draws is a statement, not a verdict.** The One-Pager's logic links
(both One-Pager pages) are drawn in `--ink` (the slide's print ink in the .pptx), never a status hue:
`--bad`/`--ok`/`--warn` already mean slip / pull-in / caution on the same slide, and `--accent` and
`--focus` each equal `--warn` in one view. A link is carried by SHAPE — the shortest orthogonal
route from the predecessor's end to the successor's (out of the item's edge at its centre line, one
vertical where the rows differ, its column chosen to pass behind the fewest bars, then the fewest
names (a bar's two date runs count with the names); round the successor's row boundary when it
must run backward), a filled head that enters the
successor's edge, a text tag for SS / FF / SF — and it is painted in TWO layers (ADR-0543, the
operator's design handoff, superseding ADR-0539's "over a halo"): its SHAFT under the items, so
every bar, diamond, name and date it passes stays readable (the names and the dates beside a bar
on a halo of the slide's ground),
and its HEAD and TAG over them. The head is a polygon of the LAYOUT's points in both painters (a
DrawingML line-end head is sized by the renderer, three times the page's); the .pptx paints each
link as two named groups, "Logic link: …" (the shaft, before the first item) and "Logic link
arrowhead: …" (head and tag, after the items, before the data-date line), and gives the labels
and the date runs outside their bar the same halo as a 1.5-pt glow. Picking an
item is shown by a ring AND a text tag (FROM dashed, TO solid), hidden in print. The pick is a
pointer accelerator: the From/To selects are the form, the no-JS path and the keyboard path, and
they carry `data-sf-nopersist` (persist.js would otherwise restore the pair just added). An
action's result renders where the browser lands after it (the links block), not in the page banner
scrolled off above the slide — and lands clear of a sticky page header (daylight's top bar is
224-458 px tall; a fixed scroll margin left the result under it).

**A swimlane reads as a waterfall (LODESTAR 2.9, ADR-0582; the operator, 2026-12-22 and 23).** Its tasks, milestones and risks stand top to
bottom by finish, then start (`reports.onepager.waterfall`, the one order of both slides; a REMOVED row by its prior finish), one to a
row. Only where that needs more than one slide, or type under 7 pt, may two share a row, and only for a gain — fewer slides, or, where the
type was under 7 pt, as many at a larger type (`paginate`, `Deck.per_row`: one choice for the whole deck): the first items of the rows still run down in order, and so do
the second. A flagged summary stands directly above the first of its own tasks in its swimlane, never beside or under one.

**A line between every two swimlanes (LODESTAR 2.9, ADR-0582; the operator, 2026-12-23)**, 0.6 pt, in the middle of the 2-pt gap, from the name
column to the chart's right edge (Compare: to the CHANGE SUMMARY's). Under the last swimlane only when it is White, half a point below
it, clear of the data-date caption. One rule says where (`reports/onepager.py` `lane_dividers`); its answer travels in the layout
(`dividers`), so no painter works out a line. The colour is `5B6675` in the PowerPoint, the PDF, Bright and print (`--lane-divider`),
the muted ink (`--text-muted`) in Marco's dark views and `--muted` on Polaris²'s two pages.

**The rows above the swimlanes (LODESTAR 2.10, ADR-0583; the operator, 2026-12-22 and 24).** Years over months is the usual timeline. The
analyst may choose one to three rows instead, each slide its own: years, half years, quarters, months, weeks, days
(`reports/onepager_tiers.py` `UNITS`, the one table of their words), calendar years or fiscal ones from October. They share the usual strip,
y 48 to 72, so no swimlane moves: three rows of 8 pt in 6-pt type (a lower row may go to 5.5), two in the usual sizes. The longest unit is on
top, in bold, and carries the shade and the solid lines; the lowest row carries the dotted ones; a hairline tells the rows apart.
A row is written whole or it is not there: every whole band's name fits its own band with 1 pt of air, else a shorter form is tried,
else the row is left out and the page says so. A period (a year to a month) is named in the middle of its band; a day's name stands ON its line
and a week's just right of it, because a bar ends at the start of its finish day. A fiscal year always says FY. The top row's names
carry their year; a name the data-date marker leaves no room for, or whose half year, quarter or month the slide's edge cuts too
short, is written without it (`H1`), only beside a name that has its year, and where even that has no room the band is blank and the
page says so, with which of the two causes it is. Years are never cut: the whole row takes `FY27`. The layout hands
out finished labels and segments (`tiers`); no painter works out a date or a line. With no choice `tiers` is not in the layout at all.
**The box, Format ▸ Timescale,** is one plain form: three lists (a unit and its wording in one entry), "Years run", and the way back, always there.
One "Apply" sends all four lists, as "Apply dates" does in the Date window's box, and Enter in a list presses it: before it nothing is sent, sorted or refused
(lead's ruling R-A195-32: while each list sent itself, the way from years, quarters and months to months, weeks and days met a refusal half way). The
answer shows the rows as sorted, two rows as Top and Bottom, and the keyboard stays on Apply; a refusal leaves the lists as they were set. Each list
carries what the slide holds (`data-ls-held`); while one says something else the box says that these choices are not on the slide yet, a redraw for
any other reason keeps them, and a sentence about a row its list no longer shows is hidden. What became of a row stands
under that row's list, tied to it with `aria-describedby`: a limit it names is true for the rows as chosen, and where only a year is
missing above a row it names the cure ("Show Years above them"); a refusal is on the banner and in the box, since with scripting off the box
covers the banner.

**The slide fills the page (ADR-0540; operator rulings 2026-09-29), and every requested link is
drawn (ADR-0543).** The rows always fill the lane area — fewer items, larger bars and text; more
items, smaller — the row pitch never capped, the text capped at `LABEL_MAX` (14 pt; a label larger
than the 16-pt title would invert the slide's hierarchy — PROVISIONAL, the operator's ruling on the
3 / 10 / 40 / 144-item renders pending). Bars and diamonds are sized from the row up to `GLYPH_MAX`
(a 27-pt bar, a 25-pt diamond; PROVISIONAL with `LABEL_MAX`), and a diamond is clamped to the
chart's edges. The slide is laid out ONCE: a link never moves an item, and there is no collision to
resolve — ADR-0540's escalation (more room between the rows, the gutter lane, the reorder within a
swimlane, the dashed last resort and the slide's footnote) is retired, because a shaft drawn under
the items cannot hide one. ONE slide wherever the list fits at a 5.0-pt label or more; past that
(LODESTAR 2.5, #738 — both programs) the fewest slides at the largest size that keeps every label at
5.0 pt or more (`reports.onepager.build_deck` / `paginate`, the `Deck`): every item on exactly one
slide, nothing left off, each subtitle ending `slide k of n` (`slide_of`), a swimlane that runs on
to the next slide named again with `CONTINUED` (" (continued)"), and a link whose two ends stand on
different slides not drawn but named (`ON_SLIDE_REASON`); the page shows one slide at a time
(Marco's pager ‹ ›) and every export and print carries every slide. Three rulings live here: the marking switch feeds the page, every PowerPoint and PDF, and the
Excel exports' printed header and footer (the operator's answer of 2026-12-10 reversed ADR-0540's
ruling (a); a writer handed no marking still prints the CUI header — over-marking, never under); **slide content drawn at the
slide's own point size — the SS / FF / SF tag, 3.8–13.8 px at 1440 depending on the slide's density
and the view's scale — is exempt from §1's 8 px floor; page-only chrome (the FROM / TO pick tag,
8.15–10 px) is not**; ruling (c) — a collision drawn and disclosed —
is moot under ADR-0543 (no route collides). The page-only axis caption ("TIMELINE BY MONTH AND YEAR", `SFChartFrame.axisTitles`)
sits in the SVG's empty strip under the legend: the lanes reach the legend on every slide now.

**The red line is the DATA DATE, and says so (ADR-0541).** Both One-Pager slides draw their red
line at the operator's data date when one is set (the **Data date** control, one setting for both
pages) and at the computer's date otherwise (in Marco, otherwise at the status date of the
schedule the page draws, where it has one — Compare: the later of the two schedules' status dates, since LODESTAR 2.6
(the CURRENT's in 2.5; ADR-0577); DD, R-84 (3)); the caption reads `DATA DATE m/d/yy`, the legend
`Data date (m/d/yy)`, the page's chip `DATA DATE yyyy-mm-dd` — never "today", which a chosen date
would make false. The subtitle's "Prepared" stays the day the slide is made and names the data
date beside it when the two differ (the deck's "generated" line likewise). The caption's baseline
sits `TODAY_CAPTION_DY` (5.5 pt) below the last lane band: at 4.5 its box lay 0.66 pt into the
band (measured in Chromium; the ink was 0.09 pt clear).

**The page is kept, and the operator's words are kept whole (ADR-0545; operator request
2026-11-30).** Four rules bind every painter of the One-Pager slide — Marco's, both Polaris²
pages, the .pptx and the PDF — and the LAYOUT owns all four (a painter still computes no geometry):
(1) **a swimlane's name is never abbreviated** — its `lines`, joined by spaces, ARE the name; it
wraps to any number of lines, steps 12 → 4.5 pt, the name column widens (`lane_col_x1` one of
108 … 210, per layout — no painter may assume 108), a lane takes blank rows for a tall name, and
only a single word wider than the cell breaks (no mark added). No ellipsis is written anywhere on
the slide; the same holds off it — the link picker's option cuts a long ITEM name, never the
swimlane before it. (2) **an item's own dates are on the slide, a bar's AT the bar** (ADR-0555,
LODESTAR 2.4) — its start date left of the bar's start and its finish date right of its end,
`DATE_GAP` (5 pt) off, each inside the bar at that end (`DATE_PAD`, 2 pt in) where it has no place
beside it, and its label then the name alone (`place_runs`; `start_label` … `finish_w`); a bar
with no place for a date keeps ONE label, `Name (m/d/yy – m/d/yy)`; a diamond's label is
`Name (m/d/yy)` — and **no variance run**: how far an item moved is content of
the **CHANGE SUMMARY** column and the change log, not decoration beside a shape — and so is what PUSHED it: since
LODESTAR 2.8.1 a switch on Compare (off by default) ends each slipped line of that column with `pushed by UID 22, 23` or the
reason, Unique IDs only, never a name and never a bare number (a risk row keeps
its impact; it is a statement about the risk, not a delta). (3) **nothing leaves the slide and no
text sits on another text or on a foreign shape**: a bar's date run stands beside its own end of
the bar, else inside the bar at that end; a label goes right of its shape, left of it,
inside its bar (never the one label of a bar whose dates have no place — the operator's ruling 5,
ADR-0555), or on rows of its own under it (`lines`, `label_y`) — there its first line
stands JUST UNDER the ink of its shape's row (the tallest shape a row holds, 3 pt of air, the
label's halo: `label_drop`), never a row pitch of empty slide below it, and it does not move
on rows too small for that — and it is always read as
ITS shape's: on the Compare slide it is placed by the CURRENT shape and never beside or under the
PRIOR ghost (a side of the row that the ghost ends is not taken; between ghost and shape only
when the gap holds it clear of the ghost and the move's connector clears it), and a row that
holds a label on rows of its own holds no shape; the title and subtitle step
down and wrap (`title_lines`, `subtitle_lines`); the legend takes the rows it needs — but its
swimlane colour chips give way before a ROW does: when keeping them would leave a row off the
slide they leave the legend (the swimlane column already carries every name on its colour), and
the slide says so (`legend_note` — among its notes, in the deck's notes and on the PDF's page
after the slide; one flag, `LEGEND_CHIPS_YIELD`); the one-slide layout (`build_layout`) still
names the LAST rows a list past its capacity cannot hold (`left_off` — a warning notice of its own
on the page, never filed under "Read with an assumption", and the deck's notes / the PDF's page
after the slide), but since LODESTAR 2.5 the deck draws those rows on the next slides, so no page,
export or print leaves a row off for want of room; only a date window leaves items off, BY NAME. Widths come from committed per-glyph advance tables
(`reports/onepager_metrics.py`: IBM Plex Sans 400 / 600, Space Grotesk 600, Helvetica), never a
flat em factor; each painter's `textLength` squeeze is a BACKSTOP for a substituted face — a slide
that needs it is a failure, and the browser proof asserts none of the seeded population does.
(4) **the data-date line never crosses a label or a bar's date run**: the layout returns
`today_gaps` and every
painter breaks the line there. **Its furniture keeps clear too**: a year label is centred where
the layout says (`years[].label_x`, never a painter's own "middle of the band") — beside the
marker when the marker stands in the middle of its year, not drawn where the band has no room
beside it — so Marco's marker (line and triangle) is whole in the year row; and the dated
caption's zone under the last band (`CAPTION_ZONE`, 7.5 pt) holds its box above the legend's
rule and above the legend's own "Data date" symbol, the one legend symbol taller than a chip.
On the two Polaris² pages the tool-wide marker
(`SFGantt.dataDateLine`, §4) is still the one mechanism; the page fits it to the slide — split at
the gaps, and its small "DD" tag removed, because that tag sits in the header zone a wrapped title
now uses. §4's "labeled `DD` / `DATA DATE`" holds by the slide's own dated caption
(`DATA DATE m/d/yy`) and its legend entry. The proof is measured, not read: an oracle that shares
no code with the layout (`tests/reports/page_space_oracle.py`) judges the model, and the boxes
Chromium, poppler and LibreOffice actually paint, over a seeded population.

**A text inside a bar takes that bar's contrast ink (ADR-0555; the operator's ask of
2026-12-01).** Over a finished part the rule below holds instead (ADR-0583). A name or a date run set INSIDE a bar is drawn in whichever of three inks has the
highest WCAG 2 contrast against the bar's fill — the view's dark label ink (the darker of its label
ink and the ink 2.2 set inside a bar), white, and its darkest ink (`--ink-darkest`: `#000000` where
the view is light, that same dark ink where it is dark) — and it must reach 4.5:1: a hue and view
on which none does fails `tests/web/test_onepager_bar_ink.py` by name. The ink is a TOKEN per hue
and view, never a hex at a call site (§0): `--lane-N-ink` in `sf-themes.css` on the Polaris² pages,
`--viz-N-contrast` in `lodestar_tokens.css` in Marco, each put on the item's group as
`--bar-ink`; the two exporters make the same choice over the print palette
(`reports/pptx.py::contrast_ink`). The palette's hues do not change. A painter applies it only
where the layout says the dates are at the bar (`date_runs`): a slide laid out with
`reports.onepager.DATE_RUNS` off is painted as 2.2 painted it, colour included. In the .pptx a
bar's two dates are text boxes of their own, named "Start date: …" and "Finish date: …", painted
with their item.

**The % complete has ONE look in every swimlane (LODESTAR 2.10, ADR-0583, R-A196-1 to 13; the operator, 2026-12-25: "uniformly shown the
same way in all swimlanes in the same color").** A schedule's bar is shaded through its Stop date, to whole days (on a split
bar, below, on the pieces only); a summary's, since Marco 3.1 (ADR-0598), to the file's status date, or to the first day work
under it was left undone. The finished part is `--done-part`, one neutral a view, and what stands against it is
`--done-opposite`: the mark at its end (its last point, never more than half of the finished run it closes; a run so
short is drawn without the bar's edge, so half of it or more is seen: R-A196-7), every letter over it, and the ground of the number, which is written in `--done-part`. In Bright and print they are the exports' `DONE_PART` and `DONE_OPPOSITE` (`reports/pptx.py`), `#1A1A1A` and
white; each dark view has a light neutral and a dark ground. The part is at least 2.5:1 from all ten bar colours, the opposite
3:1 from them and 4.5:1 from the part (`tests/lodestar/test_lodestar_lane_tokens.py`).
**Every letter takes the ink of the ground it stands on:** a text inside a bar is in the bar's contrast ink beyond the finished
part and in the opposite over it. The page cuts the text exactly at the part's edge (a clipped copy, `aria-hidden`, with classes
of its own; over the mark, which is the opposite, it is in the part's colour). A PowerPoint and a PDF give each letter one ink
(R-A196-10), so there the mark is NOT drawn where a letter would stand on it, by more than 0.05 pt of its ink (`end_mark`; the
number has its own ground and does not count), nor where a WHITE letter stands less than 0.5 pt from it, on either side, and would
melt into it (R-A196-13: "Phase II" read as "Phase I"): the part simply meets the bar. A dark letter beyond the mark (Orange, Gold,
Teal) may touch it, as it is the mark that parts it from the black. That leaves two grounds and no third ink. A letter is
in the opposite, which is read on both, where the part would take a tenth of it from the bar's own ink, else in that ink
(`over_finished`). A letter begins with its stem, so 3 % of its box is the limit. A PowerPoint's letter may stand anywhere between
its tightest place (kerned) and its widest (not kerned), each with the 1.5 % by which LibreOffice was measured to round. A text with
a letter of unknown width is in the opposite as a whole (white is 3.25:1 at least on every bar), and counts as its whole cell. The
letters are judged by their pixels, too: `tests/lodestar/test_lodestar_letter_ink.py`, nine tenths of each at 3:1.
**The number is a tag**, bold, 85 % of the text it stands in (never under 5 pt where that is as large), inside a bar and beside
one alike: a highlighted run in the PowerPoint, a drawn rounded box in the PDF and on the page. In a program that does not draw
highlights a number that stands on the finished part cannot be seen (the README says so). It is found by the place the
layout tied it to (`onepager.number_at`), never by its digits. After a name with a letter written right to left the PowerPoint
writes it between two left-to-right marks (R-A196-8); the page isolates it. What is painted is judged by
`tests/reports/percent_look.py`.
This replaces ruling 22's shade of the bar's own colour (2.5 to 2.9), which was lighter than its bar in three swimlane colours
and darker in seven.

**The % complete is a number after the name (LODESTAR 2.10, ADR-0583; the operator, 2026-12-24).** Every schedule's bar in progress, a
task's and a summary's, carries the FILE's own percent as part of its name's text (`Review 58%`): it is measured, wrapped and packed
with the name, never alone on a line and never cut from it, and it may cost a crowded slide type size or a row; no list tried gained a slide. None at 0 %, at
100 % (the check says it), on a milestone, an Excel list's or a hand item; on Compare the current bar's alone. It is not where the
shading ends: that is a date, a task's Stop or the day through which nothing under a summary is left undone. One place decides it (`reports.onepager.percent_text`);
painters write the layout's label and nothing more. The legend's key is a bare `%`, a tag like the number, never a sample number: "The file's own % complete".
**Format ▸ Hide % complete** (each slide its own) takes away the number, the shading, the end mark and both entries together, and keeps the
check and a stop's dotted line. The entry is there only where the bars drawn have a percent. It hides, it does not remove: the exports keep
every percent in their hidden record, and the PowerPoint in each bar's alt text, and the README and the USER-GUIDE say so.

**A stop in a task's work is a gap with a dotted line (LODESTAR 2.9, ADR-0582; the operator, 2026-12-23).** A
schedule's task whose work stopped for a whole working day or more is drawn as its pieces, each a
rounded box, joined by a dotted line in the muted ink; the task's own start and finish never move, a
stop with no width on the day grid is one day wide, and a piece under 3 pt is widened toward 3 pt
(the floor every bar has) into the wider gap beside it, every gap keeping at least 1 pt or half its
true width. One geometry function (`reports/onepager_splits.py`) makes the lists the layout carries
(`pieces`, `dots`, `shaded`, `mark`, and on Compare `ghost_pieces`); no painter computes a date.
`pieces` absent is a solid bar, `pieces` empty (a date window inside a stop) is the dots alone. The
done part is shaded on the pieces, and the mark (1 pt at most) stands only strictly inside one. A text stands
whole on a piece, beside the bar or whole in a stop (the dots broken around it, at least one dot each
side), never across an edge; the task's start date never heads a resumed piece at the day it resumed,
as drawn (a date window that opens on that day gives the bar one label with both dates; one that
opens on a later day of the piece cuts it, and keeps the plain bar's dates). A PowerPoint task stays
ONE shape (`Activity: …`), its dots a separate shape under it (`Work stopped: …`). The legend's
"Dotted: work stopped" stands only on a slide that shows a stop. On Compare the PRIOR outline is
drawn in its own pieces, without dots.

**A table that is the record gets its own panel, not a tooltip (ADR-0545).** The Compare page's
**Change log** — one row per item that is not plainly unchanged — is a §3 table panel (head, a
one-line description, `⤓ EXCEL`); Marco lists the same rows in its DATA drawer. The slide's
summary box may say `+N more in the change log`; it may never drop a change silently. How the two
lists were matched (by Unique ID, or by swimlane and name and why) is a notice of its own, and
rows whose Unique ID repeats are headed apart from DUPLICATE NAME rows — they ARE compared.

**LODESTAR 2.0 has a design system of its own (ADR-0543 — the operator's "Console" design
handoff, adopted 2026-10-01).** Marco no longer loads Polaris²'s sheets or scripts
(`sf-themes.css`, `base.css`, `hud.css`, `theme.js`, `gantt.js`, `chartframe.js`, `launch.*`) —
with ONE exception since LODESTAR 2.5 (#738, lane P): Polaris²'s `printguard.js`, served unchanged
as the first script of the studio's head and of the launch page's, so both programs decide by one
rule whether a browser can mark every printed sheet (else ONE marked sheet that says so). Its
tokens are the handoff's A1 "Command Deck" set in `static/lodestar_tokens.css` — verbatim except
where WCAG 2.1 AA overrode it (Bright's text-bearing tokens darkened to reach 4.5:1 on its darkest
ground, `--bg-void`; `--text-faint` kept for decoration, never for text that carries meaning) and
for the inside-a-bar inks LODESTAR 2.4 added (`--ink-darkest`, `--viz-1-contrast` …
`--viz-6-contrast`; ADR-0555) — four
views (`bright` default since LODESTAR 2.6 (ADR-0577; `dark` before) · `dark` · `contrast` · `console`) on `html[data-theme]`, saved by
`static/lodestar_view.js` under its own key (`lodestar-view`; Polaris²'s `sf-theme` values are
mapped once) — and **§0's law holds there unchanged in spirit: a hex lives once, as a token on
`:root`, never at a call site** (the marking bars' fixed `#502b85` / `#007a33` stay the one
exception, in `lodestar_shell._MARKING_COLOURS`). This sanctions ONE more token file for ONE
program; it is not a precedent for a Polaris² page. Its fonts (IBM Plex Sans / Mono, Space
Grotesk, OFL) are vendored as `static/fonts/*.woff2` with their licence beside them — the repo's
first vendored type, so `pyproject.toml`'s package-data names `web/static/fonts/*`. Its icons are
an inline Lucide sprite (`lodestar_icons.py`, ISC) — no icon font, no request. Marco's slide
has its own painter (`static/lodestar_slide.js`) over the SAME layout JSON both programs compute
(`reports/onepager*.py`), so §4's data-date line is drawn there as the layout places it — the
layout, not the painter, owns its position, size and caption (`DATA DATE m/d/yy`), which is §4's
point; Polaris²'s pages still draw it through `SFGantt.dataDateLine`. The panel toolbar is the
handoff's (help · DATA · Excel · full screen), and Marco's full-screen is its own overlay —
Polaris²'s `panelkit.js` is not loaded there. Motion follows the handoff (120/200/320 ms, the
list→slide animation, the slide's reveal) and **`prefers-reduced-motion` stills every one of
them** — the hero holds, the transit steps without pauses, the reveal and the pulses are off.

**Marco's launch page (ADR-0541, rebuilt by ADR-0543 and ADR-0597)** is its own page now, not Polaris²'s
boot screen: two columns on the graticule. On the left the name, a hero that cycles Marco's three
stories (6.5 s; still under reduced motion), **Show me the way** (six stages, 650 ms apart, ending
on a welcome panel that opens either page), **Skip to the studio**, the "go straight to the studio
next time" opt-out (`marco-launch-skip`, read before paint) and three real tiles (lists aboard,
the data date, the stage; an em dash when empty). On the right Marco himself (below), alone; under both the six
stages. The list→slide animation left this page on the operator's word (2026-12-28) and teaches on the studio's empty page
only. It has **no sound and no canvas** (§8 binds Polaris²'s hum; Marco
plays none). §7a's four rules hold: both marking bars and the drawer from the same functions, real
facts or `—`, theme-following (the A1 views), reduced motion STILL not blank. Marco's favicon and
its Desktop shortcut carry the same picture — his head on an orange square (`tools/lodestar/build_icon.py` draws it from the
page's own drawing; a compass, and a ✦, before ADR-0597).

**Marco the robot (ADR-0597; the operator's picture, 2026-12-21 and 28)** is an ILLUSTRATION, and the one place where a view does
not change the colours: his paints are fixed (as the marking bars are) and stand in the drawing (`web/lodestar_marco.py`), most of
them the stops of gradients that nothing else may read. What the view does change is two tokens round him: the ink of the name's
letters (`--marco-word`) and the light behind him (`--marco-glow`), which holds his dark outline on a dark ground. He stands in
three places — whole on the launch page, 495 px wide where the window has room, his head as the mark in the header, his
head in one colour (the text's own) on the page shown after Quit — and **nowhere else**: never on a slide, an export or a print, never
over the marking bars or the handling notice, and he never moves on a working page. His motion is CSS alone: a story of nine
seconds, once, and then he breathes and blinks. **Motion that goes on has a control (WCAG 2.2.2):** the small Pause under him stops
every part where it is, and where no script runs, so that it could not work, he stands still. A click plays the story again, and
every rule outside the motion is the last pose, so reduced motion shows him whole and still.

**A swimlane's background (LODESTAR 2.8.1, ADR-0581)** is its own tint (band 16 %, name block 28 %) or the analyst's choice of
White or Grey, over the whole swimlane — band, name block, CHANGE SUMMARY box — while its bars, 3-pt edge and legend chip keep its
colour. White `FFFFFF` and Grey `E2E2E2` in Bright, print, the PowerPoint and the PDF; on the page White paints nothing and Grey is an
ALPHA token (`--lane-ground-grey`), so the month lines still show, and in the dark views it is the most that keeps every bar at 3:1. The background and the bar and milestone colour are two
things, chosen in two panes, each named for what it colours (the operator, 2026-12-22): never "swimlane colour" for the bars.

**The Marco frame** — a header 56 px high (taller only in a window of 1,000 px or less, where it wraps: the command box
gives way first, then the tagline, so the marking switch, Undo, Redo and Quit are in view down to 360 px — ADR-0581; the mark, the two pages as `nav` links with
`aria-current=page` — not ARIA tabs, they navigate — the command palette, Undo / Redo, the view
menu, the marking switch, Quit), a menu bar under it, a side panel that holds only the REQUIRED
fields, a status bar — keeps the compliance chrome whole. **The menu bar (LODESTAR 2.8, item 12)**
is File · Edit · View · Format · Data · Help, each menu a `<details>` (the drawer's no-script
pattern) holding real controls — a plain form per action, never a form in a form; the exports
as download links; an entry that does not apply to the page or its state is left out. With the
script: one menu open at a time, a click outside or Esc closes it, ↑ ↓ Home End move in it and
← → to the next, choosing an entry closes it; an open menu draws over an open pane. A control
that needs input (title, date window, timescale, swimlane background colour, bar and milestone colour, hand items, logic links, Excel columns,
risks, restore, driving slack, the session log, the keys) is a **pane** under the bar — hidden
unless it is the `:target` or holds it (so every 303 landing opens its pane with scripting off),
a dialog with the script (Esc or its close link shuts it and the keyboard returns to its menu
entry). The bar is the studio's third swapped region (`bar`, beside `main` and `rail`), sits
UNDER both marking bars and every overlay in the stacking order, and is hidden in print; every
id the header and side panel carried survives exactly once. **The side panel** shows the file
chooser (PRIOR and CURRENT on Compare) and the example while nothing is drawn, and a schedule's
swimlane-and-flag card while those are not chosen; once they are satisfied it is empty, gone
(`.ls-rail:empty`), and the slide takes the full width — the keyboard that satisfied the card
goes on to the next required field, else to the Data menu's head, never to the page's body. The
frame keeps the compliance chrome whole: the CUI bars top and bottom, the handling & export-control drawer from the
ONE copy of the prose (`htmlkit._DRAWER_HTML`, its `{where}` slot naming the frame's own marking
switch), and the marking defaulting to CUI and feeding the page, every PowerPoint and PDF, and the
Excel exports' printed header and footer (the shared writer prints the CUI header whenever it is
handed no marking — over-marking, never under; the switch's title names "the page, PowerPoint,
PDF and Excel", never "export"). The frame's banner is a `<header>` again:
`base.css`, which made every `<header>` the dark views' left rail, is no longer loaded. Its
author's credit (name and a bare `mailto:` — never a web link, never pre-filled) is in the header
strip and the status bar on every page, and never on the exported slide, the printed slide or in
the deck's author field. Every control is a plain form underneath (scripting off → the v1 routes →
303), and the script only accelerates it: the same server renders the regions the script swaps in.

## 8. Audio (the Boot Audio Hum rule — ADR-0328)
Sound in this tool is SYNTHESIZED WebAudio, never a shipped asset (the air-gap and the lean
wheel/installers both stay trivially true). An `AudioContext` is created/resumed ONLY inside a
genuine user-gesture handler (autoplay policy — a programmatic event never primes); playback
scoped to one page phase must FADE (≤200 ms) before any navigation, never hard-cut. Any sound
that starts automatically carries a VISIBLE mute + volume control near the sound's home
(WCAG 1.4.2 asks for a control, not silence — the operator chose audible-at-low-gain defaults),
persisted in localStorage under the `sf-*` house pattern. Every gain change is a ramp (a stepped
gain clicks). Generative patterns beat loops: a shuffled-bag pattern has no loop point and so no
seam to mix. The one shipped sound is the Launch Sequence's Boot Audio Hum
(`static/launch_audio.js`); anything louder, longer, or on more pages is a new operator decision.

## 9. The Claude Design page layout — the `.cd-*` family (ADR-0451 · ADR-0456)
The operator's second design pass (`00_REFERENCE_INTAKE/Mission Ops Redesign v2.dc.html`, the
artboard per chapter) is being adopted **one page per session**, the ADR-0451 way: the artboard is
recovered by EXECUTING the canvas (its runtime needs React/Babel — `npm pack` them, patch
`support.js` to local paths, set `sfops-boot.skipNext` and `sfredux-guided` so neither the boot nor
the teaching card covers the screen, then screenshot `section[data-screen-label="NN …"]` in all
four themes) and the page is re-arranged into that layout with **every id, form byte, panel,
toolbar glyph and figure it carried before** ("don't modify any of the functionality"). Rules:
- **Blocks are not panels.** A design surface that is new to a page is a `.cd-block` (or the
  page-prefixed `.vol-block` that preceded it), never `.panel`: the promotion census pins each
  page's `.panel` count, and a block must not join jarvis's broad `html[data-theme=jarvis] .panel`
  rule. Existing panels keep their `.panel` shell verbatim inside the new grid.
- **One cursor.** The version chips (`.cd-chip[data-idx]`, served by the page, one per version)
  call the SAME step/render the page's stepper already drives; the active chip follows the index
  wherever it was moved from. The primary button is the page's own play control, restyled.
- **Chips carry no `id` and no family word** — the control census recognises families by
  id+className (`zoom|fit|pan|entire|play|prev|next|step|cf-btn`), so a chip named `cd-chip` is
  never mistaken for an undriven stepper, and the chips' effect is proven by a browser driver.
- **Not everything in a mock ships.** A mock figure (`61 %`, `8 of 12`) is never ported; a mock
  control with no engine data behind it (a WK grain over monthly profiles) is not built; a mock
  glyph the page's contract forbids (▦ DATA on /cei) stays absent. Each omission is named in the
  page's ADR.
- **Prose beats reuse the page's own words** (`chrome._EXPLAINERS`) rather than adding new prose
  to the loaded-terms audit surface; a "How to read this" block is that explainer in the open.
- Verify in all four themes by render (`render-verify`), and diff the DOM census (panels · forms ·
  chart bars · zero page errors · nothing wider than the viewport) against the pristine page.
- **A page whose master play control is CREATED by its script mounts it into the strip** (ADR-0460,
  /trend): the page serves a `#<page>Master` slot inside `.cd-cursor`; the script appends its
  existing `#sfPlayAll` (restyled `.cd-play`) / `#sfStepAll` there instead of its old `.panel`
  wrapper, ids and handlers untouched. When the steppers are per-chart (the `sf-frame` trios), a
  chip clicks the Next buttons that already exist until every chart shows that version, and each
  stepper publishes the frame it is showing as `data-frame` so the cursor can count — the cursor
  follows the FIRST framed chart. No new master control is minted (a ◂ Back with no page master
  behind it is a new in-family control, not a restyle).
- **The vocabulary is one family since the third page (ADR-0460):** `cd-cursor` · `cd-play` ·
  `cd-chips` · `cd-chip` · `cd-pill` · `cd-master` · `cd-note` · `cd-options` · `cd-grid` with
  `cd-grid-2` (1.1fr / .9fr) and `cd-grid-12` (1.2fr / .8fr) · `cd-stack` (a column of two
  surfaces) · `cd-block` / `cd-read` / `cd-beat-*`. /volatility's `vol-*` cursor classes were
  aliased onto it; only its page-specific `vol-block` / `vol-row` / `vol-kpi` / `vol-band` remain.
- **A byte-frozen page script (r11 `PAGE_SCRIPTS`) or a line-pinned axis caption changes only by
  a DELIBERATE, dated re-baseline** — and an edit above a line pin is a same-line-count edit
  (ADR-0460 replaced six single lines in `trend.js` / `margin.js` / `trend_drill.js` and added its
  new function below the last pin, asserting the pin lines `[483, 587, 712, 830, 920]` unchanged).
- **A page whose master is SERVER-rendered inside a panel is re-homed, not mounted** (ADR-0464,
  /forecast): the page serves the `#<page>Master` slot and the script MOVES its existing stepper
  nodes (`appendChild` keeps ids, listeners and the reduced-motion branch) into it, restyling the
  play control `.cd-play`; a chip clicks the stepper's own Next the number of times that lands it on
  that version, and the stepper publishes `data-frame` on the chart host so the cursor can follow.
  Off the strip (one version, no slot) the stepper renders exactly as before.
- **Execute the canvas over loopback HTTP, never `file://`** (ADR-0464): `support.js` injects the
  npm-packed React/Babel with a `crossorigin` attribute, and a `file://` origin is `null`, so Chromium
  blocks the local scripts by CORS and the app never boots (blank screenshots, the artboard section
  present but hidden). `python -m http.server --bind 127.0.0.1` on the patched copy is the whole fix.
- **A page with no version cursor still wears the family** (ADR-0465, /onepager-compare — the fifth
  page, built NEW on the design rather than migrated): the artboard is the "Library One-Pager
  Timeline" section (`setScreen('op')`), whose shape is kicker · takeaway · notices · ONE slide panel
  with the ▦ / ⤓ / ⛶ strip · the intake below. A compare page adds `cd-grid-12` (the summary panel
  beside a `cd-block cd-read` "How to read this" from its own `_EXPLAINERS` entry), `cd-grid-2` for
  the TWO intake slots as `cd-block`s (blocks, not panels — the page's `.panel` count is the slide and
  the summary, nothing else), and a `cd-block cd-read` rules block that states every matching rule
  the operator has not yet ruled on as the CURRENT rule, in the open. A delta encoding must survive
  print, PowerPoint and all four themes, so it is carried by SHAPE — a dashed ghost, an arrow with a
  head, a text tag — and colour only reinforces it; the browser and the .pptx paint the same layout
  numbers, and a slide that says "slipped" in one and not the other is a defect. The mock's ⛶ PRESENT
  label stays unported (the r11 vocabulary is ⛶ ENLARGE).
- **A page whose tiles share ONE grid that its enlarge and export contracts span keeps that grid**
  (ADR-0468, /performance — the sixth page): `.is-big` spans `#perfGrid`'s columns and the script
  re-points every `[data-export]` under it per step, so the design's numbered panels become
  `<h2 class="cd-band">` headings (`grid-column: 1 / -1`) that regroup the tiles VERBATIM in the
  design's order — bands, not panels (`.panel` 18 → 18). A contract test that zips tiles to mounts
  POSITIONALLY is a premise pin on order: re-derive the tuple to the served order, dated, and leave
  every per-tile assertion alone. The reading block reuses the page's own `_explain` beats, hoisted
  into module constants (and re-exported from `web.app` `X as X` — the monolith split contract), when
  the page has no `_EXPLAINERS` entry. The server-rendered stepper is re-homed as ADR-0464's was; the
  one edit above a line-keyed pin is same-line-count and publishes `data-frame` + syncs the chips in
  the same task (ADR-0466), so no observer is needed when every control funnels through one function.
- **A per-file drill wears the cursor strip as NAVIGATION** (ADR-0470, /card — the seventh page): a
  card has no stepper and no frames, so the strip holds one `<a class="cd-chip">` per loaded version of
  the ACTIVE project (`ordered_versions()`, oldest first), the open version `on`, linking to the sibling
  page, with the family's `vN · file · DD` pill and a `cd-note`; no `data-frame`, no master, served only
  with two or more versions (one version renders exactly as before). A mock's Law-1 footnote ("nothing
  leaves this machine") is never ported as a static sentence — an assurance derives from the session's
  measured backend locality and is withdrawn when the gateway is armed (ADR-0396). A page's `.panel`
  count includes the chrome's Ask panel: a pin counts what the page SERVES.
- **A single-card artboard maps to the masthead-first order** (ADR-0471, /wbs — the eighth page): when
  the design is ONE card and the page already IS that card in verbatim panels, the migration is the
  ORDER (the takeaway leads — the pristine page put its Field-roles picker above its own takeaway), the
  family's navigation strip for a per-file drill (`components._version_chips`, descended from `card.py`
  the moment a second extracted module referred to it — ADR-0351's rule; `route`, `cursor_id` and the
  note's noun are parameters, the card's bytes unchanged), and the page's own picker in the options
  position between the strip and the card, byte-for-byte. A mock's row click, its in-table encodings
  and its footnote wording are not layout: the click is a drill-floor change (priced, never built
  blind on a byte-frozen script), the footnote is the panel's own read-me line with the ENGINE's basis
  (a mock never redefines a metric — /wbs's SPI(t) is count-based, the mock said duration-weighted),
  and the Continue footer is the chrome's spine. The Library and Control screens execute with the
  canvas's own keys (`setScreen('wr')` WBS Rollup · `'ic'` Schedule ID Card · `'sd'` Standards ·
  `'sk'` Scorecards …), and the executed artboard's own DOM census (h1 · buttons · selects · rows) is
  recorded beside the page's so a reader can tell the design's figures from the tool's.
- **A selector row is ported as NAVIGATION that hides nothing** (ADR-0475, /standards — the ninth
  page, and the first Control screen): where a mock SELECTS one of N sections and hides the rest, the
  page serves `.viz-controls.cd-cursor` with one `<a class="cd-chip">` per section anchored to that
  section's panel (`anchor=` on the section helper) and keeps every section rendered. Hiding is a
  functionality change, not a layout: a section behind a click is one a reviewer cannot Ctrl-F, print
  or read beside its neighbours, and the `cd-note` must SAY the chip only jumps ("nothing is hidden
  behind it") so it is never mistaken for a filter. No chip is `on` — an anchor list has no selected
  state, and marking one asserts a state the page does not have (contrast ADR-0470's per-file drill,
  where the open version genuinely is one). **A count printed on a chip is a `len()` of the sequence
  the table renders**, never a constant beside it, so the chip cannot outlive its table — and the same
  rule gives every family the mock's take line in the page's OWN existing idiom rather than the mock's
  wording. A mock's extra column is ported with the ENGINE's identifier (`metric_id`), never the
  mock's own decomposition of it. A mock's ⤓ labelled for data no endpoint covers is never ported
  (ADR-0327's rank-3 law); a mock's status word the engine does not have (`INFO` against
  PASS/FAIL/NA) is never ported, because a mock is never a metric definition. **A mutation battery
  can only bite where the value varies:** a count that is structurally constant on every fixture in
  the repo (DCMA always 16, SEM always 10) cannot be distinguished from a hardcode by any test —
  aim the pin at the family that DOES vary (Fuse reads 9 with one file loaded, 14 with two) and
  record the rest as unverifiable rather than pretending the green means something.
- **A grid of cards that holds the page's verbatim wide tables lays them out FIXED and wraps
  anywhere** (ADR-0484, /scorecards — the tenth page, the second Control screen): the artboard's
  `repeat(auto-fit, minmax(320px, 1fr))` grid (`cd-grid-3`) puts three framework cards side by side
  at 1440 px, and each card's four-column `table.scorecard-table` was WIDER than a third of the page
  at its natural width — 449 / 585 / 466 px inside a 374-px card (console / apollo / jarvis), with
  daylight's card scrolling 463 against its 453 — and apollo scrolled the DOCUMENT sideways (1527 px), the UI-03 class. Inside the grid the
  table is `table-layout: fixed` with a chip-sized Result column, and its cells `overflow-wrap:
  anywhere` (+ `hyphens: auto`) as the last resort; the chips themselves are `white-space: nowrap`
  so a verdict never reads "PAS / S". Measure the fit with element RECTS and per-cell
  `scrollWidth − clientWidth`, never the panel's `scrollWidth`: jarvis's corner brackets sit at
  `right:-1px` on every panel by design, and a rect cannot see text spilling inside a fixed cell.
  **Each of the two rules alone keeps the table inside its card** (a wrap-anywhere cell has a
  one-character min-content, so even an auto table shrinks) — a battery must mutate both together
  to prove the geometry pin, and the wrap rule alone to prove the spill pin. The family's cursor
  strip serves a page that picks its version by QUERY (`_version_chips(..., query="file")` →
  `/scorecards?file=<key>`; the path form is byte-identical by default). A mock's card-head score is
  ported from the ENGINE's own field (`Scorecard.score`, one decimal — the page's percentage idiom,
  never the mock's integer), prints `—` with an EMPTY bar when nothing is scored, and wears the
  ACCENT role: the mock's pass / caution / fail thresholds on that score are a claim the engine does
  not make, and INFO drawn as a caution colour asserts a caution the engine never raised. A mock's
  compact status-pill rows are not the page's table (a display-changed `<table>` loses its
  semantics — priced, not built blind); its reserve tiles, its "no new simulation runs" note (FALSE
  here — the card RUNS the Monte-Carlo on demand) and its calendar-day figure (not in the payload)
  are never ported. Three instruments of this unit were found weak BY the battery and rebuilt: a
  slice that ended at the reserve card's own shell could not see a reserve card pulled INSIDE the
  grid; a class extractor that stopped at the first space read `"cd-score-bar ok"` as clean; and a
  prose word-search flagged the bar's own "checks pass". **Grep the artifact FIRST** for any string
  you are about to assert absent — `cal d` lives inside the CUI notice's "technical data".
- **A mock's status-date selector is ported as NAVIGATION to where that version's state is set,
  never as a client-side state** (ADR-0489, /margin — the eleventh page, the third and LAST Control
  screen): the executed artboard's `v0`…`v5` chips were DRIVEN and re-pointed every KPI tile to the
  clicked status date (`7 wd` → `44 wd`) — a selector STATE, and "don't modify any of the
  functionality" is the standing rule. The page serves one `<a class="cd-chip">` per solvable version
  (the SAME population rule the provenance chip uses — `_solvable_versions_keyed`, one function
  projected two ways, so a chip can never name a version that contributes no bar) linking to
  `/analysis/<key>`, where that version's margin set is confirmed (the mock's "Which activities ARE
  margin?" card IS that page's per-version form and stays there); no chip is `on`, and the pill names
  the version the takeaway and the tiles already read — built from the SAME `months` list as the
  takeaway, so the two cannot disagree. A mock's ⓘ callout that repeats a glossary the page already
  carries inside a panel is that glossary HOISTED to the masthead as a `.cd-block cd-callout` (moved,
  never duplicated — a count pin; the block is the one frame, the `<details>` inside it loses its
  own). Two chart panels of one viewBox each go into an EQUAL two-column grid (`cd-grid-11`, the
  mock's `1fr 1fr`; the SVGs scale with `width: 100%`), so the geometry pin reads each panel's SVG
  and every child of its head strip against the panel's rect — the whole-series provenance chip is
  the element that would overrun a half-width head. A mock sentence that is TRUE of the engine
  (`_erosion` extrapolates only on a negative slope) may become the panel's own read-me line, proven
  on the fixture that exercises the rule (a growing margin → no zero date, a `—` tile); a mock's "no
  second simulation" is FALSE where the panel runs the SRA on demand (as on /scorecards), and a mock's
  ON / OFF toggle for an overlay the page draws whenever its dates are entered has no state to toggle.
  Two red-first lessons: a chip-effect test that LOOPS over the chips passes on a page with none —
  assert the count first; and "Where it lands" is the chrome's own chapter link, so it can prove no
  footer absent (grep the artifact first, AGAIN). A battery lesson: a pin that compares a helper's
  output to its own output in the page (`_margin_rate_control(30.0) in page`) proves the page EMBEDS
  the helper verbatim, not that the helper is unchanged — the helper's bytes are pinned by their own
  modules, and the mutant for the embedding pin is a MODIFIED embedding.
- **A hidden tooltip box is still scrollable overflow** (UI-03, WP8 / ADR-0472): `[data-sf-hint]::after`
  is absolute, 340 px wide, `visibility:hidden` — on a right-aligned host (every `.viz-controls` row's
  Reset-view button, the family's strip included) it extends past the viewport and the document scrolls
  sideways on every page at 1440 px. Measure `document.scrollingElement.scrollWidth`, not element boxes;
  the fix (render the box only on hover/focus, pinned across the census's 34 page states) is priced in
  the WP8 report, not made blind.
