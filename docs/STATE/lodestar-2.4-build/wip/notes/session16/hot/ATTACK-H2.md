# ATTACK-H2 — H-A2, second plan attacker on DESIGN-H-v2 ("v4"). Started 2026-12-11 02:14Z. Written as I go.
Probes: hot/probes/H-A2/. Tree wt/HOT a6e81648 read-only (only `git archive`, `git status`).

## 0. Ground
- Read whole: _COMMON-S16, R-104, R-112, DESIGN-H, ATTACK-H (interim), DESIGN-H-v2, notes/H-A1.md, notes/H-D2.md.
- v4 applied to MY copy from DESIGN-H-v2 §4's text (`applyv4.py` -> `H-A2/v4/`). `diff v4/base.css H-D2/protoV4/base.css`:
  differs ONLY by H-D2's two comments (`/* R-104 (Law 1): ... */`, `/* R-104: guarded ... */`) — RULES IDENTICAL: H-D2's
  prototype agrees with DESIGN-H-v2's text. No other src file differs (sha1 of every src file: only base.css).
- H-A1's `proto` = DESIGN-H §9 (v1), scoped: `diff H-A1/proto/base.css v4/base.css` = (1) v4 has `position:fixed!important`
  (v1: `position:fixed`), (2) v4 has rule G; nothing else. So: H-A1's LIFTED results transfer to v4 iff no rule beats v1's
  unforced `position:fixed` on any page (checked in §d'); every GUARDED H-A1 result (mx-guard-*, ma guarded deck) is v1 and
  v4 CAN change it (rule G) -> re-run on v4.

## g. MERGE-AHEAD: a real merge-tree (no browser)
- scratch repo `H-A2/mt` (objects by alternates; nothing in the real repo written); v4 committed on a6e81648 = a520435b.
- `git merge-tree --write-tree a520435b 40419ef2` -> `76e7df039717b009770a2588cf02284af4e374e5`, exit 0: NO CONFLICT.
- `git show 76e7df03:.../base.css | cmp - v4/base.css` -> `merged-base.css==v4`; `git diff --stat 40419ef2 76e7df03` -> only
  base.css, `11 +++++++++++`. (#738 remote `refs/pull/738/head` 0f800349 is an ancestor of the local b738 HEAD 40419ef2.)
- Extracted: `H-A2/m738` (the merged tree), `H-A2/b738` (#738 head).
- LODESTAR under the merge (no browser): servers `srvLC.py` (= H-A1 srvL, K=3 timeline-107) from b738 (8877) and the
  MERGED tree m738 (8878); `curl | sha1sum` of `/ /launch /onepager /onepager-compare` + 7 LODESTAR static assets: 13 of 13
  EQUAL; `/static/base.css` and `/static/printguard.js` 404 on both. LODESTAR's pages cannot change under v4 (same bytes).

## h. The hostile page-rule class (Q7) — census of what the product ships (no browser)
- `cssscan.py` over every `static/*.css` and every `<style>` in `web/*.py`, main AND #738: (A) a rule on html/body that
  makes a containing block for fixed boxes (transform / filter / perspective / will-change / contain / zoom /
  backdrop-filter / container-type / content-visibility): NONE. (B) rules whose subject can be a bar or a body child and
  set display / visibility / position / opacity / font / color / background: only base.css's own (the bars, ADR-0566's
  guard), hud.css's bar colours (beaten by rule B's `!important` ink/ground), `lodestar_studio.css`'s
  `body.ls-app *{visibility:hidden}` (LODESTAR pages only: base.css is linked ONLY by `chrome._LAYOUT` (:84) and
  `launch.py` (:173); LODESTAR's shell links lodestar_tokens/studio.css only — grep), and #738's
  `body.op-paged>:not(.op-print-pages){display:none!important}` (the deck). (C) z-index >= 2147483000: none. (D) top layer:
  `chartframe.js` requestFullscreen only (screen).
- FOUND, a page-wide input the design never names: `theme.js` (:74, :97) sets `document.documentElement.style.zoom` from
  the operator's "Size" menu (`chrome.py` :1215 `#uiScale`: 0.9 / 1 / 1.1 / 1.25 / 1.5 / 1.75, persisted in localStorage
  `sf-scale`). CSS zoom on the root scales the bars' `2vw` font, `2.6vw` inset and `7vw` room. MEASURED below (zoom 0.9
  and 1.75, cheap route and dialog).

## e. Pins on v4 (one file per run, `pinsN.sh v4`, logs `H-A2/pins/v4-*.log`) — the 23 non-browser readers of base.css / print
`test_lodestar_pyz 36 passed` · `test_lodestar_server 119 passed` · `test_accessibility 12 passed` · `test_activity_drill 9` ·
`test_adr0188_batch 5` · `test_airgap 5` · `test_app 32` · `test_axis_titles 35 passed, 3 skipped` · `test_dd_line_ledger 36` ·
`test_gantt_consistency 16` · `test_header_and_loading 3` · `test_home_shell 10` · `test_launch_sequence 8` · `test_nasa_theme 8` ·
`test_onepager_bar_ink 12` · `test_portfolio_shell 14` · `test_responsive 3` · `test_sec_hardening 9` · `test_sra_view 19` ·
`test_static_cache 4` · `test_target_and_theme 22` · `test_version_chip 4` · `test_visuals 28` — every one passed (= H-D1 s11's
counts on main). The 12 browser files (pinfiles.txt `B`): queued after the dialog (chainD.sh), see below.
- H-A1's chain2 pins on ITS `proto` (= v1: v4 minus rule G and minus `!important` on position) — testimony for the
  lifted state only: cui_marking `30 passed`, print_guard `113 passed`, print_noprint `1 passed`, onepager_bar_ink `12`,
  accessibility `12`, axis_titles `35 passed, 3 skipped`, r11_panel_contract `25`, ui_control_effect_census `59 passed`.
- H-A1's own witness `wit.py` NEVER RAN: every `wit-*.log` ends `TypeError: can only concatenate str (not "Request") to
  str` (its route handler `serve(route, extra=extra)` receives the Request as `extra`) then `Page.goto: Timeout`. Its
  `hostile.py` carries the same handler bug. So ATTACK-H's H2 / H4 / hostile items had NO result: re-done by me (wtC.py).
- H-D1's scratch witness (`dw_test.py`) as H-A1 ran it: main `14 failed in 26.64s`, proto(v1) `14 passed in 25.13s`, mT
  (top bar not fixed) `14 failed` — testimony on v1, superseded by my v4 runs below.

## f. The cheap witness, MY form (`wtC.py`: headless shell via `chrome_kwargs()`, `page.pdf` margin 0 + the injected
`@page{margin:M!important}` x3 appended to the served base.css, the dialog's own paper sizes; read by MY `rdC.py` =
pdftotext -bbox + pdftoppm ink; session = srvA's (timeline-005 + TP5 + TP4 v1/v2), flashes consumed). 20 cases
(`cases-wit.json`). Mutants of v4 (`mkmut.py`, each = v4 + ONE edit): mTop (top bar display:none), mBot (bottom bar
display:none), mR (rule R dropped), mG (rule G dropped), mH (rule H dropped), mInk (top bar ink #fff), mFix
(position:fixed dropped), mImp (`!important` dropped from position), mInset (top/bottom:0), mPx (font 11px).
- (my wtC first ran with `612pt` paper sizes: `Page.pdf: Failed to parse parameter value: 612pt` -> main / v4 / mTop / mBot
  produced nothing; units fixed to inches (= pt/72); those four re-run.)
- mR `wit-mR.log`: help-L-0 `under 330` (e.g. `machine.`, `Formula`, `Definition`), every lifted case `under` 141..502 -> RED.
- mFix: help-L-0 `no_top[2..26] no_bot[1..26] under 16` -> RED. (guarded cases stay green: bars in flow there anyway.)
- mInk: every case `ink 255.0/0.0` (the text is still in the PDF: a pdftotext-only witness would pass it; the ink check is
  what turns it red) -> RED only by the ink check.
- mH: `band 12/14h ... BW['8.2%'...]` (tp5), `under 1 ['DISK']` at 0.5 scale -> RED by "no glyph in the bar's band".
- mG (rule G dropped): lifted cases all green; guarded portrait green; `guard-paged-L-0-land under 14
  UW['browser','cannot','mark','every']` -> RED on ONE case only (= H-D2's dialog finding N1). The W8 twin is red only
  in LANDSCAPE with body.op-paged: a builder twin run portrait only would SURVIVE.
- FINDING Z (PRODUCT, LAW 1, the design's lifted rules): `zoom175-L-0` (UI "Size" 175 %, localStorage `sf-scale=1.75`):
  `no_top[1..43] no_bot[1..43] hgt []` on mR / mG / mH / mInk / mFix (all carry v4's bar rules unchanged). pdftotext of
  sheet 2: `CONTROLLED` x 10.7, `UNCLASSIFIED`, `INFORMATION`, `•` x 574.0..584.2, then NOTHING: "CUI" is off the
  paper (`pdftotext -layout`: `CONTROLLED UNCLASSIFIED INFORMATION • C`). Cause: `font:2vw` + `letter-spacing:.12em` +
  `white-space:nowrap` makes the line 58.5 % of the page width; the root zoom (theme.js) multiplies it by 1.75 = 102 %,
  start-aligned overflow cuts the end. Paper-independent (A5 `no_top[1..82]`). zoom 0.9 A5: 12.9 pt glyph box (font 7.56 pt).
  v4 itself + the real dialog: below.
- MAIN (`wit-main.log`): every injected-margin case RED — help-L-0 `n 23 no_top[2..23] no_bot[1..23]`, A4 `n 21`, A5 4pt
  `n 41`, Legal `n 19`, tp5 L `n 11 no_top[1..11]`, s50 / s200 / landscape / UNC / jarvis likewise; plain page.pdf
  `help-L-plain n 21 no_top[] no_bot[]` GREEN (the plain route cannot witness: DESIGN-H s3 confirmed).
- V4 (`wit-v4.log`): every case GREEN — help-L-0 `n 26 no_top[] no_bot[] under 0 band 0/0h hgt [20.88] ink 214.9/0.155`,
  A4 24, A5 4pt 46, Legal 20, tp5 L 12 / A5 13, s50 9, s200 69, land 45, UNC 26, jarvis 26, hostile body>div static 26,
  guarded x4 `n 1`, under 0 — EXCEPT `zoom175-L-0 n 43 no_top[1..43] no_bot[1..43] hgt []` and `zoom175-A5-0 n 82`
  (FINDING Z on v4 itself).
- FAITHFUL (`anaC.py faith`: sheet count + every sheet's marking lines (y0, y1, on) within 1 pt):
  main dialog (H-A1 out-main, same tree, same Chromium) vs my main witness: help Letter None `[23, 23] differ 0`, help A4
  None `[21, 21] 0`, tp5 Letter None `[11, 11] 0`, help Letter Minimum(hf off) `[23, 23] 0`; Custom 4 vs margin 0:
  `differ 1` (sheet 1, 4 pt shift: expected).
  v1 dialog (H-A1 census / mx; v1's lifted rules = v4's but for `!important`) vs my v4 witness: help L None `[26, 26] 0`,
  tp5 L None `[12, 12] 0`, help A4 None `[24, 24] 0`, tp5 A5 None `[13, 13] 0`, help L None landscape `[45, 45] 0`, help
  Legal None `[20, 20] 0`. (v4's own dialog: B3 below.)
- Mutant reds (`wit-m*.log`), each BY NAME of the check that catches it:
  mTop `help-L-0 no_top[1..26]` (every lifted case) · mBot `no_bot[1..26]` · mR `under 330` · mFix `no_top[2..26] under 16` ·
  mInset `no_top[1..26]` (tp5 `hgt []`: the edge line leaves the sheet) · mInk `ink 255.0/0.0` (pdftotext alone: GREEN) ·
  mH `band` HUD glyphs (`8.2%`, `DISK`) · mPx `hgt 11.39` (= 6.7 pt) Letter, `7.04` (4.1 pt) at 0.5 — red only by a SIZE
  check · mImp: every case green EXCEPT `hostile-type-L-0 no_top[2..26]` (W9's twin needs the hostile page rule) · mG: only
  `guard-paged-L-0-land under 14`. Every mutant is red on at least one case; four (mInk, mPx, mImp, mG) only by a
  specific check/case — the builder's W-list must carry ink, size, the hostile type rule and the LANDSCAPE paged guard.

## FINDING Z — UI "Size" (root CSS zoom) truncates the v4 bar's marking; at 175 % it REGRESSES the guarded sheet
`zoom-v4.log` / `zoom-main.log` (cheap route, margin 0, /help; `sf-scale` set before load as theme.js reads it):
| case | main | v4 |
| zoom 1.1 / 1.25 / 1.5 Letter | unmarked 1..23 / 2..24 / 2..30 (the defect) | n 26 / 28 / 37, all marked, hgt 22.96 / 26.1 / 31.33 |
| zoom 1.75 Letter | 2..34 unmarked | `n 43 no_top[1..43] no_bot[1..43] hgt []` — the line is `CONTROLLED UNCLASSIFIED INFORMATION • C` |
| zoom 1.75 A5 landscape | 2..64 | `n 110 no_top[1..110]` |
| zoom 1.75 UNCLASSIFIED | 2..34 | n 43 all marked (its line is shorter: it fits) |
| **zoom 1.75 GUARDED (no userAgentData)** | **n 1, marked (hgt 24.63: main's in-flow bar wraps)** | **`n 1 no_top[1] no_bot[1] hgt []` — the guard sheet's marking truncated** |
| zoom 1.75 + `@media print{html{zoom:1!important}}` ("fixZ") Letter / A5; zoom 0.9 A5 + fixZ | — | n 26 / 44 / 44, all marked, hgt 20.88 / 14.33 / 14.33 |
- Verdict: PRODUCT (LAW 1), in v4's rule B (`2vw` + `.12em` + `nowrap`) x theme.js's root zoom. At 175 % (a menu option
  of the product) every v4 sheet's only marking at None loses "CUI", and ADR-0566's ONE guarded sheet — marked on main —
  loses it too (a regression, not only an unmet line). 150 % fits (88 % of the width). A candidate (measured, cheap route
  only): `@media print{html{zoom:1!important}}` — the print ignores the screen's Size menu (a behaviour change: LEAD).
  Dialog confirmation: B3 `mx-zoom*` / `g-zoom1.75-*` below.

## h (measured). Hostile page rules on v4, lifted, margin 0, /help Letter (`cases-host.json`, `host-v4.log`)
HOLD (26 sheets, all marked, under 0): `body>div{position:static!important}` (0,0,2) · `body{padding:0!important}` ·
`body>div{color:#fff!important}` (rule B's ink wins) · `main{margin-top:-60px!important}` · `main{position:relative;
z-index:2147483647}` · `html,body{height:100%;overflow:hidden}` (1 sheet, marked: content lost, as on main).
UN-MARK: `@layer pg{body>div{position:static!important}}` (TYPE-ONLY, layered: `no_top[2..26]`) ·
`body>.cui-banner{position:static!important}` later (2..26) · `body .cui-banner.cui{position:absolute!important}` ·
`body>div{display:none}` (TYPE-ONLY, not even !important: `no_top[1..26] hgt []`) · `body>div{visibility:hidden}` ·
`body>div{opacity:0}` · `body>div{transform:scale(0)}` · `body>div{clip-path:inset(50%)}` (all TYPE-ONLY, 1..26) ·
`body{transform:translateZ(0)}` / `body{will-change:transform}` (2..26) · `body{filter:grayscale(1)}` (1..26) ·
`html{contain:paint}` (2..32) — a containing block for fixed boxes, TYPE-ONLY · `body>div{font-size:3px!important}`
(`hgt [3.11]`: 1.8 pt, illegible) · `body{zoom:.5}` (`hgt 10.44`: 6.1 pt < the 7.5 pt floor) ·
`body.X{padding:0!important}` later (`under 330`).
- So DESIGN-H-v2 §3 item 4 / §4 "`!important` on `position` = a type-only page rule cannot un-fix them" / "holds every
  type-only page rule" is FALSE as worded: it holds ONE unlayered type-only `position` rule; a LAYERED one, and type-only
  rules on display / visibility / opacity / transform / clip / filter / contain / will-change / font / zoom, un-mark. (TEXT
  for ADR-0568 / Q7's wording.) None of them is in the product today (census above) — but theme.js's root `zoom` IS
  (FINDING Z).

## a (part 1). Default: main vs v4, every route, the REAL dialog (B2: 88 runs, fresh servers 8871/8875/8876 main and
8872/8873/8874 v4 visited in the SAME order, so the one-shot flashes fall alike; tickets read back `m0 Letter sc100` x88)
- `anaC.py words out-B2` (every printed word but the marking lines, the HUD and bare numbers, as a multiset): **44 of 44
  pages `LOST 0`, `gained 0`** (help 4551 = 4551 words, 32 -> 37 sheets; analysis/TP5 3208 = 3208, 10 -> 13; mission
  633, 6 -> 10; …; UNC and empty-session pages alike). H-A1's main2 "LOST 27 on home / 4 on onepager" was the one-shot
  upload flash (`Loaded 1: TP4_DataCenter_v2`, `Loaded 110 item(s) from list-005.xlsx.`) consumed earlier on its proto
  server by its census — NOT the remedy (my fresh-server pairing shows 815 = 815 and 1713 = 1713).
- v4 at Default: 44 of 44 runs `no_top[] no_bot[] under 0 band 0` (tab-B2.txt).

## B0 — main in the REAL dialog by MY driver (drvC; tickets read back) — RED, and the witness's oracle on main
`m0-help-Letter-None m1 Letter n 23 no_top[2..23] no_bot[1..23]`; A4 None n 21; A5 None n 40 `no_top[2..40]`; Legal None
n 19; Minimum hf OFF (`hf0/1`) n 23 = None; **Minimum hf ON (`hf1/1`) n 24 `no_top[2..24] no_bot[]`** (bottom margin box
on, top line 1 pt over the edge — = H-D2); Custom 4 n 23; tp5 Letter None `no_top[1..11]`; tp5 A5; landscape n 36; 50 %
(`sc50`) n 8; zoom 1.75 n 35; guarded (noUAD) and Ctrl+P with scripting off: n 1 (bars in flow, main's form).
FAITHFUL, main dialog vs main witness (`anaC.py faith`): help Letter / A4 / Legal None, tp5 Letter None, landscape, 50 %,
Minimum hf off, guarded, zoom 1.75: **`sheets_marking_lines_differ 0`** on 9 of 9 (23/23, 21/21, 19/19, 11/11, 36/36, 8/8,
23/23, 1/1, 35/35); tp5 A5 None 13/13, differ 1 (the LAST sheet, its in-flow bar 7.5 pt apart; on/off status equal —
= H-D1's tp5 A5 note).

## a (part 2). The CENSUS at None on v4, the REAL dialog (B1: H-A1's 44 routes re-pointed at MY v4 servers; tab-B1.txt)
**44 of 44 runs: `m1 Letter`, every sheet `no_top[] no_bot[] under 0 band 0/0h oth 0`** — every route of the app (home,
brief, briefing, cei, compare, curves, driving-path, evm, evolution, forecast, groups, help 26, integrity, launch 1,
margin, mission, onepager 2, onepager-compare, path, performance, portfolio, resources, ribbon, risks, scorecards,
scurve, settings, sra, standards, trend, volatility, workbench, analysis/card/wbs TP5, analysis_NOPE, the empty
session's home / onepager / trend / analysis_x, UNC help / analysis / onepager / home: no CUI line on any UNC sheet).
Glyph box 20.88 (= 12.24 pt), ink mean <= 216, dark >= 0.149.
- v4 dialog vs v4 witness: help `[26, 26] differ 0`, analysis/TP5 `[12, 12] 0`, UNC help `[26, 26] 0`.
- Words at None vs Default are not compared (different pagination by design); Default main vs v4: part 1 (0 lost).

## b. The MATRIX on v4, REAL dialog (B3, 61 runs, tab-B3.txt; every ticket read back as asked)
Every lifted run below: EVERY sheet top + bottom ON the sheet, `under 0 band 0`, no foreign marking:
- /help x Letter / A4 / A5 / Legal x Default (37 / 35 / 51 / 26) / None (26 / 24 / 45 / 20) / Minimum hf OFF (`hf0/1`: 26 /
  24 / 44 / 20) / Minimum hf ON (`hf1/1`: 27 / 25 / 49 / 21) / Custom 4 (26 / 24 / 47 / 20); Custom 9 26, Custom 18 26;
  Minimum with hf LEFT at Chrome's default (`hf1/1`, 27).
- /analysis/TP5: Letter None 12, A5 None 13, Letter Minimum hf on 12, Letter Default 13.
- scale (`sc50/150/200` read back): Letter None 9 / 51 / 69 (glyph box 20.88 at all three: print vw follows the page
  area — H3 SURVIVED), Letter Default 200 % 76, A5 Default 200 % 71 (11.58 + 13.64), tp5 None 200 % 27.
- landscape (`L1`): Letter None 45, A4 Default 60, Legal Minimum hf on 32, tp5 A5 None 21.
- themes: daylight / apollo / jarvis 26 each; jarvis + Background graphics ON 26; console + bg ON 26 (bg OFF everywhere else).
- UNCLASSIFIED: Letter None 26, tp5 A5 Default 17, Letter Minimum hf on 27 (`oth 0`: no CUI text).
- UI Size (root zoom): 0.9 Letter None 26 (18.77), 0.9 A5 None 39 (glyph 12.87 = 7.5 pt: AT the floor), 1.75 Letter
  Default 76 (margin boxes carry it) — and **1.75 Letter None `n 43 no_top[1..43] no_bot[1..43] hgt []`, 1.75 A5 None
  `n 83 no_top[1..83]`: FINDING Z CONFIRMED IN THE REAL DIALOG.**
## c. ADR-0566's guard on v4, REAL dialog (B3 `g-*`; nothing but the two bars and the notice on the sheet)
`g-help-Letter-None` n 1: bars `57.5..78.4` and `190.2..211.1` ON, notice between, under 0, other lines = the notice only;
Ctrl+P with scripting OFF (`marks=None`) identical; Letter Default n 1 (+ margin boxes); A5 Default 1; tp5 A5 None 1
(39.8 / 165.8); /onepager 1; UNC 1 (no CUI text); Letter None landscape 1 (74.0 / 195.5); Legal None landscape 1 (94.9 /
223.1); A4 Default nojs 1. Nothing of a schedule: the non-marking lines are ONLY "This browser cannot mark every printed
sheet. Print this page from Microsoft Edge or Google Chrome." (all 10). Main for contrast (B0 `m0-g-*`): bars 1.0 / 131.5.
**EXCEPT `g-zoom1.75-help-Letter-None`: n 1, NO on-sheet marking line; its lines read `CONTROLLED UNCLASSIFIED
INFORMATION • C`, notice, `CONTROLLED UNCLASSIFIED INFORMATION • C` (FINDING Z in the guard sheet, real dialog).**
(My reader's "top 15 % / bottom 15 %" does not apply to the one guarded sheet — bars in flow by design; judged above.)

## g (dialog). MERGE-AHEAD printed: #738 head (b738) vs the REAL merged tree m738 (= `git merge-tree` 76e7df03), B5
- LODESTAR (8877 vs 8878, K = 3, timeline-107): /onepager None 3 / 3 sheets, Default 3 / 3 — marking lines equal on every
  sheet (`differ 0`), words 1778 = 1778 (`lost 0`). /onepager-compare None: ONE BLANK landscape sheet on BOTH (no text,
  rasterized: white) — #738's own behaviour with no compare loaded, unchanged by the merge (NOTE for LODESTAR's owners,
  not this hotfix).
- POLARIS One-Pager deck K = 3 (8879 vs 8880), LIFTED: Letter None 3 / 3, Default 3 / 3, A5 None 3 / 3, Minimum hf on
  3 / 3 — `differ 0`, words 1808 = 1808 on all four: the deck is untouched by v4 (rule R's `:not(.op-paged)` scope and
  #738's own hide rule). (Its bottom strip stands at y 481.7 of 612, i.e. not in the bottom 15 %: #738's layout, the same
  on both.)
- GUARDED deck (noUAD): b738 portrait bars 1.0 / 131.5, landscape 1.0 / 115.0; **m738 portrait 14.7..35.6 / 147.5..168.4,
  landscape 18.5..45.5 / 140.0..167.0, `under 0`**, the sheet's only other text is the notice (= H-D2's v4 numbers).
  Scripting off: m738 1 sheet, 57.5 / 190.2. m738 /help None: 26, all marked (b738: 23, 2..23 unmarked = main's defect).
- The 12 browser files on v4 (chainG, one file per run, `pins/v4-summaryB.txt`): audit `3 passed, 2 skipped, 7 xfailed`
  (the 2 skips = not a git work tree: = H-D1 on a main archive) · lodestar_frame_browser `49 passed` ·
  lodestar_page_space_browser `41 passed` · lodestar_studio_browser `55 passed` · boot_screen_chromium `16 passed` ·
  **cui_marking_every_sheet_browser `30 passed`** · **print_guard_non_chromium_browser `113 passed`** · print_noprint `1
  passed` · r10_performance_contract `1 failed, 21 passed` — the failure is
  `test_panelkit_click_drives_a_performance_tile[jarvis]` (`AssertionError: [20, 19]`), the ENVIRONMENT-ONLY red _COMMON-S16
  names (red on the untouched tree) · r11_panel_contract `25 passed` · r12_library_toolbar `17 passed` ·
  ui_control_effect_census `59 passed`.
- So on v4: NO pin moves in any of the 35 files (23 + 12), DESIGN-H-v2 §7's "none" SURVIVED.
- mClone (`box-decoration-break:clone` dropped, padding kept): help-L-0 `under 329` (`Formula`, `Definition`, …) on every
  lifted case -> RED (H2's twin, re-run on v4: the clone, not the padding alone, keeps content out from under the bars).

## FINDING Z in the REAL dialog, guarded (B6, drvC, noUAD + `sf-scale`)
- MAIN guarded, zoom 1.75, None: `n 1`, bars ON the sheet at 1.5..26.1 and 229.5..254.1, full marking (main's in-flow bar
  wraps; its 11 px font is zoomed but not nowrap).
- V4 guarded, zoom 1.75, None (B3 `g-zoom1.75-help-Letter-None`): `n 1`, NO on-sheet marking line; text
  `CONTROLLED UNCLASSIFIED INFORMATION • C` twice. V4 guarded zoom 1.75 Default: the bars read `… • C` too; only the 8 pt
  margin boxes (which a non-Chromium browser does not paint) carry the full marking. V4 guarded zoom 1.5 None: full
  marking (86.6 / 285.4).
- => In a browser the guard exists FOR (no margin boxes), at Size 175 % v4's ONE guarded sheet carries a truncated marking
  where main's carried the full one: a LAW 1 REGRESSION introduced by rule B (font 2vw + nowrap) reaching the guarded
  state (rule G keeps B's font). Candidate fixes for the lead (each UNMEASURED in the dialog except fixZ in the cheap
  route): `@media print{html{zoom:1!important}}` (fixZ: zoom 1.75 Letter/A5 and 0.9 A5 all marked, 20.88/14.33); or rule
  G restoring `white-space:normal` + main's font in the guarded state; or a smaller vw that fits 1.75 (<= 1.7vw).

## PREMISES — ATTACK-H's H1..H14 and the three it found false, settled AGAINST v4 (command -> printed line -> verdict)
| # | premise (v4) | evidence (mine unless named) | verdict |
| --- | --- | --- | --- |
| H1 | a fixed bar prints on every sheet at every dialog margin | B1 census 44/44 None all `no_top[] no_bot[]`; B3 4 papers x Default/None/Min hf off/Min hf on/Custom 4 (+9, 18, Min left) all marked; B2 44/44 Default | SURVIVED — EXCEPT root zoom 1.75 (FINDING Z: marking truncated) |
| H2 | the cloned room keeps content out from under the bars | `under 0` in all 44+44+61 v4 runs; twins mR `under 330`, mClone `under 329` | SURVIVED (twins re-run on v4) |
| H3 | print vw = the page area after margins/scale/shrink | B3 sc50/150/200 glyph 20.88 constant; landscape 27.03 (= .02 x 792 x 1.706); witness s50/s200 20.88 | SURVIVED |
| H4 | the injected-zero page.pdf is a faithful witness | main: 9 of 9 cases `differ 0` vs my dialog (+ 4 vs H-A1's); v4: 3 vs my dialog, 6 vs H-A1's v1 dialog, all `differ 0`; tp5 A5 last sheet 7.5 pt (status equal) | SURVIVED (Chromium 158 only) |
| H5 | nothing but the HUD is fixed and printed in the bands | `band 0` (non-HUD AND HUD) on every v4 dialog run; mH puts HUD glyphs back (`8.2%`, `DISK`) | SURVIVED |
| H6 | the guard prints ONE marked sheet (noUAD; scripting off) | B3 g-* 10 runs n 1, two bars on the sheet, only the notice besides; nojs Ctrl+P same; module 113 passed | SURVIVED — EXCEPT zoom 1.75: the guard sheet's marking truncated (REGRESSION vs main, B6) |
| H7 | the screen does not move | every added line is inside `@media print` (enclosing at-rule check); measured: scr3.log below | see (d) |
| H8 | no existing assert moves | 35 files on v4: all pass but the named env-only r10[jarvis] | SURVIVED |
| H9 | the bar's ink/ground beat every theme | B3 daylight/apollo/jarvis/jarvis+bg/console+bg: ink mean <= 215, dark >= .15; mInk -> 255/0.0 | SURVIVED (jarvis+bg now measured in the dialog) |
| H10 | #738's deck composes | real merge-tree clean; B5 deck lifted b738 = m738 (lines + 1808 words) x4 settings; guarded deck on the sheet, under 0; LODESTAR bytes equal 13/13 | SURVIVED |
| H11 | a printer's unprintable band <= the inset | no printer, no cups (`ls /etc/cups`: absent) | UNVERIFIED |
| H12 | Chromium 131..157 behave alike | `/opt/pw-browsers`: only 1243 = 158.0.8127.88 (`google-chrome --version` = the same) | UNVERIFIED |
| H13 | "Headers and footers" unavailable | FELL (H-A1/H-D2); v4 at Minimum hf ON `hf1/1` and OFF `hf0/1`, 4 papers + landscape: all marked; Default/None/Custom read `hf0/0` (unavailable) | FELL as worded; the line it carried is MET |
| H14 | script cannot see the dialog's margin | not probed; nothing is built on it | UNVERIFIED (not load-bearing) |
| F1 (H13) | — | above | — |
| F2 (N1: fixed bars harmless when guarded) | v4 rule G | mG witness: `guard-paged-L-0-land under 14` (notice under the bar), v4 0; dialog m738 guarded deck 14.7 / 18.5 on, under 0 | v4 FIXES it; the twin is red ONLY landscape + op-paged |
| F3 (N2: hostile page rules) | `!important` on position | host-v4.log: holds 6, un-marks 17 shapes incl. TYPE-ONLY layered/display/visibility/opacity/transform/filter/contain/will-change/clip/font/zoom | the class FALLS wider than v2 states; none shipped; theme.js's root zoom (shipped) -> FINDING Z |
| N3 (new) | the bar fits the sheet's width at every product setting | zoom 1.75: `… INFORMATION • C`, dialog + witness, lifted AND guarded | FELL -> FINDING Z |
- CSP (curl -D of /settings and /static/base.css, main 8871 vs v4 8872): identical CSP header (sha1 equal on both paths;
  `default-src 'self'; object-src 'none'; …`); v4 changes no markup or script (src diff = base.css only). test_airgap 5 passed,
  test_sec_hardening 9 passed on v4.

## R-104's ACCEPTANCE LINES on v4 (as DESIGN-H-v2 states it)
1. Every sheet of every POLARIS page carries the marking at Default / None / Minimum / Custom — **NOT MET at UI Size 175 %**
   (FINDING Z: `mx-zoom1.75-help-Letter-None n 43 no_top[1..43]`, the bar reads `… INFORMATION • C`); MET otherwise:
   census 44/44 at None, 44/44 at Default, /help + tp5 x 4 papers x all margins (B3).
2. Every paper / scale measured, portrait and landscape — MET (Letter/A4/A5/Legal; 50/100/150/200 %; landscape x4) except
   Size 175 % (Z).
3. Background graphics OFF — MET (every run bg0 but the two bg1 runs, also marked).
4. Headers and footers on or off — MET (Minimum hf1/1 and hf0/1 on 4 papers + landscape; elsewhere unavailable `hf0/0`).
5. No content row covered — MET: `under 0 band 0` on every v4 dialog run (B1 44, B2 v4 44, B3 61, B5 m738 11), the zoom-1.75 runs having no on-sheet bar to cover.
6. ADR-0566's guard prints ONE marked sheet (no userAgentData; scripting off) — MET at Size <= 150 %; **NOT MET at 175 %
   (`g-zoom1.75-help-Letter-None`: no on-sheet marking; main's guard sheet at 175 % is marked: a REGRESSION).**
7. POLARIS²'s / the One-Pager deck's own print rules hold — MET (B5: deck lifted identical b738 = merged; guarded deck one
   sheet, bars on it, notice clear; LODESTAR bytes and prints identical).
8. Nothing of a schedule added — MET (guarded sheets: only the notice; no new text; HUD removed).
9. CSP unchanged — MET (header sha1 equal).
10. A witness RED on main that CI can run — MET as a design: my injected-zero witness is red on main on every case,
    green on v4 but Z, faithful to the dialog sheet for sheet (main 9/9, v4 3/3 + 6 v1); every mutant red, four only by a
    specific check (ink, size, hostile type rule, landscape paged guard). CI's `browser` job not in `check`'s needs (Q4)
    and the zoom input is not in the design's witness list: UNVERIFIED that the builder's W1-W9 would catch Z.
11. MERGE-AHEAD — MET: real `git merge-tree` clean, merged base.css = v4; deck (K = 3) and LODESTAR printed under it.

## d. The SCREEN (main vs v4), measured
- Structural: every line v4 adds sits inside an `@media print` block (my enclosing-at-rule walk over v4's base.css:
  lines 269-277 and 312-313 -> `['@media print']`).
- Measured (`scr2.py`, ONE server = v4 8872; each case loaded with base.css replaced by MAIN's bytes "A", as served "B",
  and "A" again = the noise floor; every element's box + its computed style (properties SORTED: unsorted custom-property
  order made every element "differ" even A vs A — my first two runs, `scr.log` / `scr2.log`, are void for that reason) +
  a full-page screenshot): /help x 1400 / 700 x 4 themes, /analysis/TP5 x 1400 x 4 themes (+ 700 console / daylight),
  /onepager x 2 x 4, / x 2 x 4 (30 cases, `scr3.done.jsonl`, `scr4.log`): main-vs-v4 differing elements 0 in 23 cases;
  the rest are `DIV.cf-tip` (a hover tip, also in the noise column) and `DIV.cf-title` on /analysis (probe
  `scrprobe4.log`: `A0==A1 True B0==B1 False A0==B0 True` — load-to-load variation, not the stylesheet). Pixel boxes
  that differ main-vs-v4 also differ in the noise column (caret/clock regions, e.g. `(264, 97, …)`). /analysis 700
  apollo / jarvis NOT run (cut for time). H7 SURVIVED.
- H-A1's chain4 (hostile.py, scr.py) produced nothing usable: hostile.py has the route-handler bug; scr.py pointed at
  8861, whose server had exited (`ERR_CONNECTION_REFUSED`).
