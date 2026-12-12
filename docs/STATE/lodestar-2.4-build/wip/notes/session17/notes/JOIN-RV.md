# JOIN-RV — lane JOIN re-verifier (R-149 / R-151 candidate A). Session 17, lead A183. Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
T = $B/wt/JOIN (READ-ONLY). Scratch $B/scratch/JOIN-RV/. Started 22:35Z (date -u).
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, A181, A182, A183 (R-149..R-151), lanes/JOIN.md, JOIN-FIX(+RETURN), JOIN-FIX2(+RETURN).
## In progress
## DIFF (22:36Z): `git -C T status --short` = only ` M src/schedule_forensics/web/static/base.css`; `git diff HEAD` +5/-1: rule B's
  ink (color #000 / background #fff / border 0 / box-shadow none, !important, text unchanged) moved out of `body>.cui-banner{…}` into ONE
  rule `body>.cui-banner,.cui-banner.op-print-mark{…}` + a 3-line comment, inside the print block. Nothing else (no app.css, no test).
  Braces balanced (the old rule closes at `nowrap}`, the new closes at the old `box-shadow:none!important}`).
## Copies: $R/base (src+tests+pyproject, base.css = HEAD's), $R/m1 (T with `.cui-banner.op-print-mark` dropped from the new selector).
## Probes (MINE): probe/allstyles.py (every element's FULL computed style incl ::before/::after + box, 3 pages x 4 themes x 4 states),
  probe/cmpall.py; probe/rdrv.py (own PDF reader: marking lines from pdftotext -bbox letters joined, band across the sheet width at 150 dpi:
  ground = commonest colour, ink = darkest pixel in the line box, chroma>60 share; BW iff ground>=245, ink<=40, coloured<0.5%).
  rdrv sanity on JOIN-FIX2's surviving PDFs: m1-console 4 lines ground (80,43,133) 0 BW; m1-jarvis (58,22,96) 0 BW; T-jarvis 4/4 BW; Tc-daylight 6/6 BW.
## DECK FILE WHOLE on T (22:35-22:37Z, Chromium 158 headless-shell, PW 1.63.0): "63 passed in 109.25s".
## MUTANT m1 (copy $R/m1: `.cui-banner.op-print-mark` dropped from the new rule; import proved under m1): deck file "24 failed, 39 passed
  in 105.20s", all 24 at test_onepager_deck_browser.py:580 (inks == banners); the 24 names == JOIN-FIX2's red-on-T names (diff empty
  after the path prefix). RED BY NAME.
## REAL DIALOG (22:41-22:47Z): driver = JOIN-FIX2's probe/dlg.py COPIED to $R/probe/dlg.py (+ MEDIA / SCALE / RV_UNCLASS args; full CfT 158
  headed under xvfb-run, window.print() -> chrome://print, the dialog's own model set, TICKET READ BACK, its own Save); reader = MINE (rdrv.py);
  page size from pdfinfo. 21 runs, every ticket = what was asked (dest Save as PDF):
  base (HEAD base.css) console bg OFF None A4: 2 sheets, 4 strips ground (80,43,133), 0 black-on-white -> RED FIRST in the dialog.
  m1 jarvis bg ON None A4: 4 strips ground (58,22,96), 0 BW -> RED.
  T /onepager K2 A4 None: console/daylight/apollo/jarvis x bg OFF and bg ON (8 runs): each 2 sheets x 2 strips, ground (255,255,255) ink (0,0,0), chroma 0.
  T daylight bg ON Default; jarvis bg ON Minimum; /onepager-compare K3 apollo bg OFF Default (3 sheets), console bg ON Minimum (3 sheets);
  LETTER (792x612): console bg OFF None, jarvis bg ON Default, compare K3 daylight bg OFF None; dialog Scale 150 % (apollo bg ON None),
  75 % (daylight bg OFF Default); UNCLASSIFIED session ("UNCLASSIFIED • NO CUI CONTROLS ASSERTED"): jarvis bg OFF None A4, console bg ON
  Default LETTER. ALL 19 T runs: every sheet 2 marking lines, black (0,0,0) on white (255,255,255), coloured share 0.0: 84 of 84 strips BW.
  LOOKED (50 dpi PNG, sheet 1): T jarvis bg ON None black-on-white strips top and bottom; base console purple strips.
  The full browser's own start-up calls to www.google.com:443 refused by the proxy (7x; the browser's, not the app's — as R-98 / FIX2 found).
## SCREEN (in progress 23:10Z): allstyles.py first cut too slow (50 MB/state over CDP, killed at 500 s); second cut hashed in-page but
  computed-style key ORDER varies run to run (custom properties) -> every element "differed" (raw JSON of a .cui-banner: dicts equal, order
  not). Third cut: keys sorted, loopback port normalised; base then T running (~7 min each). R-104 twin anchors in T's base.css: each count 1
  (_BAR_INK, _BAR_FONT, _FIXED, _HUD_RULE, _SIZE_RULE, _CLONE, _BAR_Z).
## NEXT: compare styles; then cui_marking WHOLE, print_guard WHOLE, print_noprint, ci_wiring, precommit, pyz + build --check, ruff/format; m2 on marking.
## SCREEN UNCHANGED — MEASURED (23:05-23:20Z; probe/allstyles.py: every element's FULL computed style incl ::before/::after, keys sorted,
  port normalised, + its box; base (HEAD base.css) vs T; /onepager K2, /onepager-compare K3, /help; 4 themes; states screen-rest,
  screen-built (after beforeprint), print (emulated), screen-after (afterprint); 130,792 vs 130,796 element-states):
  SCREEN states (89,773 element-states compared): every differing element is one that changes BY ITSELF — control probe/noise.py on base
  alone, two reads 400 ms apart + document.getAnimations(): `.sf-nudge` (animation sf-nudge, every page/theme), jarvis BODY (::after
  animation sf-scan), the sysmon chips' `.sm-bar i` (inline width = the machine's live CPU/RAM %, sysmon.js setChip), and one `.cf-tip`
  (chartframe.js ensureTip: created lazily on a hover, /help daylight, T run only). 0 CSS-caused screen differences.
  PRINT state: the ONLY non-dynamic differences are the 40 `.op-print-mark` strips (K2 2x2 + K3 3x2, x4 themes): theme ink ->
  color rgb(0,0,0) / background rgb(255,255,255) (e.g. apollo white on (80,43,133) -> black on white), box-shadow none where a theme set
  one, and the BOTTOM strip loses the theme's 1px top border (rgba(255,255,255,.12)) -> its height 23.5 -> 22.5 px (the bars' own border 0).
  The /help body bars: identical in print. NOTE (expected by R-149's "the page banners' ink", rule B carries border 0): 1 px on the bottom strip.
## GATE on T (23:22-23:28Z, one file per run, logs $R/gate/): cui_marking WHOLE "89 passed in 168.37s"; print_guard WHOLE "122 passed in
  117.50s"; print_noprint "1 passed"; print_marking_ci_wiring "10 passed"; precommit_blocklist "179 passed" (the CSS comment trips no
  census); test_lodestar_pyz "36 passed" (lockstep green: no archive member changed -> NO REBUILD; base.css is in neither MODULES nor
  server.py STATIC_ASSETS — read: lodestar_tokens / studio / launch .css only).
## In progress 23:28Z: m2 (copy $R/m2: the whole new ink rule removed) on the marking module; then build_lodestar --check, ruff, format.
## m2 (copy $R/m2: the whole new ink rule removed — bars AND strips lose rule B's ink) on the marking module: "2 failed, 87 passed in
  190.97s": `test_mutation_white_ink_goes_red_by_name` (its anchor: `assert 0 == 1`, 'the rule is not where the twin expects it') AND
  `test_mutation_position_without_important_goes_red_by_name[type-only-rule]` — the latter's message is "Browser.new_context: ('the rule is
  not where the twin expects it', 'color:#000!important;background:#fff!important')": the white-ink twin's route handler raised, its
  Page.goto timed out (30 s), and the handler's error surfaced in the NEXT test. So BOTH reds are m2's, not load (JOIN-FIX2 called the
  second "a load timeout, not m2" — a slip in testimony only; nothing ships). Same 2 names as JOIN-FIX2's m2 run.
## build_lodestar.py --check: "lodestar/LODESTAR.pyz is current (1,950,110 bytes)"; ruff "All checks passed!"; format "2444 files already formatted".
## FINDINGS
- PRODUCT: none. TEETH: none for this diff (m1 red by name on the deck file, 24 = FIX2's 24; m2 red by name on the marking module).
- NOTE N1 (pre-existing, main too; JOIN-FIX2's NOTE confirmed): no positive witness reads the print ink as BLACK ON WHITE — the deck test
  holds strips == bars and >= 4.5:1, the marking module holds legibility; the exact ink is held only by the mInk twin's anchor literal.
  By reading (NOT run): a later print rule that re-grounds both bars and strips in another legible colour would keep the anchor count 1 and
  pass every test. The real-dialog runs above are the only black-on-white evidence.
- NOTE N2: the bottom strip's print height drops 1 px (the theme's 1 px top border removed by the shared rule's border:0) — the bars' own
  border 0; the deck file's layout asserts all pass.
- NOTE N3: a route-handler error in the marking module's twin leaks into the next test (test isolation), seen under m2 only.
## UNVERIFIED: CI's Chrome for Testing 160 (Chromium 158 only here); a non-Chromium real print (none on this machine); the strips at the
  screen Size menu != 100 %; the operator's machine / a real printer.
## VERDICT: PASS (23:42Z, date -u).
