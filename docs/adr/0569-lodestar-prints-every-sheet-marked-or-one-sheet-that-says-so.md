# ADR-0569 — LODESTAR prints every slide on a sheet of its own between its two marking strips, or ONE marked sheet that says it cannot; the print guard is POLARIS's, served unchanged; a deck printed before its slides arrive is that one sheet, never slide 1 alone (lane P, LAW 1)

**Status:** Accepted · **Date:** 2026-12-18 · **Extends:** ADR-0565 (every printed sheet carries the marking),
ADR-0566 (a browser that cannot mark every sheet prints one sheet that says so), ADR-0568 (every margin) ·
**Amends:** ADR-0543 ("LODESTAR no longer loads any of Polaris²'s sheets or scripts" — it now loads ONE:
`printguard.js`; the amendment block stands at the head of ADR-0543) · **Part of:** ADR-0575 (LODESTAR 2.5.0, the
unit) · **Rulings:** R-77 (the operator's answer 1), R-100 Q2-Q12, R-168, R-169 (Q-a … Q-j), R-170, R-173, R-181,
R-182, R-186, R-187, R-189, R-191, R-195 (P-6), R-198, R-199, R-200, R-201, R-202 · **Version:** LODESTAR 2.5.0
(`web/lodestar_shell.py` `VERSION`; `lodestar/LODESTAR.pyz` of the frozen head 419c1e0: 2,016,613 B, 60 members,
sha256 `4f34c4f2…cf1b`) · package: 1.0.321, set by the close-out (R-202 (b); `main` reads 1.0.320 on 2026-12-18; the
frozen head 419c1e0 still reads 1.0.320)

> Rulings R-n are the lead's, in `docs/STATE/lodestar-2.4-build/wip/notes/session*/LEAD-RULINGS-A*.md` (R-1 … R-187
> in sessions 10-19, R-188 … R-202 in `session20/LEAD-RULINGS-A186.md`). An agent named in a table is a workflow agent;
> its RETURN is under `session19/lane-notes/` or `session20/lane-notes/` by that name. Every figure below is copied from
> the RETURN or ruling named beside it; the writer of this ADR re-read those files and checked the tree facts marked
> "(tree)" against 419c1e0. A figure not re-run by the writer is testimony, as QC-2 says.

## Context — the defects, measured on #738 before the lane

- **E-04-F1: a deck sheet was a fixed 7.3 in tall.** `lodestar_studio.css` printed `.ls-print-page{height:7.3in}`, so on
  any paper or scale other than Letter / A4 at 100 % a K-slide deck did not print K sheets with two strips each
  (DESIGN-P-v3 §1 P3, P-F2: the committed twin's K = 2 deck printed 5 sheets `[1,0,2,0,1]` on A5 / Executive / B5 /
  Statement / Letter 120-130 % / A4 110 %; the K = 3 list 7 sheets `[1,0,2,0,2,0,1]` on A5). Confirmed by stage E's two
  verifiers (R-89).
- **No print guard.** A browser LODESTAR cannot drive (no `Chromium` >= 131 brand; Firefox, Safari, simulated) printed the
  deck with no guarantee; the launch page, an empty studio and an empty Compare printed ONE UNMARKED sheet (DESIGN-P-v3
  §3.5, "T: ONE UNMARKED sheet").
- **N4 / R-168: "Selection only" printed a blank unmarked sheet** — on #738 and on `main`'s released LODESTAR "2.4.0":
  a triple-clicked rail sentence or a title box's selection, Ctrl+P, the box ticked -> 1 sheet, Chrome's own header /
  footer only (DESIGN-P-v3 §2 table, P-F2 / P-A2, real dialog). Content-free in every row measured.
- **Found after the lane, by CI (R-198, R-199): a deck printed before its slides arrive was SHORT.** 2.5's paged deck
  serves a deck page without its slides and fetches them from `/api/state` at boot; the browser's own print (Ctrl+P)
  before that answer lands printed the one-slide zone: ONE marked sheet, "slide 1 of K", slides 2..K silently missing;
  a LOST boot answer was never asked again, so every print from that page — the Print button too — was that one sheet
  (PW-DIAG, PW-CHECK). Created by 2.5's paged deck; not a marking defect (every sheet that printed was marked), but the
  silent short print this project refuses.

## Decision

1. **The sheet is the page area** (`lodestar_studio.css`, inside `@media print`): `.ls-print-page{height:100vh;
   box-sizing:border-box;overflow:hidden}` replaces `height:7.3in`. The K = 1 fixed zone and the print-time
   `.ls-root{position:fixed}` are unchanged (the latter is load-bearing: removed, the slide prints three times).
2. **No `@page` margin boxes in LODESTAR** (R-100 Q2): every sheet carries its marking IN the flow — the deck's strips,
   the K = 1 zone, the guard's sheet.
3. **One detection rule for both programs:** LODESTAR serves POLARIS's `web/static/printguard.js` UNCHANGED, as the
   FIRST script of the studio frame's head and of the launch page's head (`lodestar/server.py` `STATIC_ASSETS` gains
   `"printguard.js"` (tree: server.py :214); `web/lodestar_shell.py` `_HEAD`; `web/lodestar_launch.py`). For LODESTAR its
   three blocks do: (a) the brand rule (Chromium >= 131 sets `html.sf-print-marks`); (b) "print from the top" — a
   **no-op here**: LODESTAR's document cannot scroll (DESIGN-P-v3 N1: `scrollTo(0,1400)` -> `[0,0]` on every page);
   (c) the selection is cleared on `beforeprint`, so the dialog does not offer "Selection only" — and the selection is
   **not given back** (R-168).
4. **The guard sheet** (`web/lodestar_shell.py` `print_guard(unclassified)`): one body child, two server-rendered marking
   bars (`data-ls-mark`, so the in-page marking switch repaints them), `PRINT_GUARD_NOTICE` (= POLARIS's
   `_PRINT_GUARD_NOTICE` word for word; a test holds them equal) and `PRINT_NOTHING`. Guard mode (no brand / scripting
   off) prints ONE sheet: marking, notice, marking. Lifted mode with nothing to print (launch, empty studio, empty
   Compare) prints ONE sheet: marking, "Nothing on this page prints…", marking. The stopped page stays unguarded
   (R-100 Q9).
5. **The guard's CSS is held three ways** (unlayered; id-boosted; inside `@layer`), as R-70 / R-71 hold POLARIS's, and —
   R-182, loop 3 — the guard's CHILDREN are forced too (`display` and `position:static`) in the same three copies, so the
   (0,0,1) page rules `body *{display:none!important}` and `body *{position:absolute!important;top:-300in!important}` can
   no longer blank it (P-FIX3: child plain (0,3,2), id (1,3,2); lifted element (0,5,2), lifted child (0,6,2) — recomputed
   by hand by P-RV3).
6. **CI gates it** (R-187 TEETH-CI, raised at R-201): job `print-marking` (in `check`'s `needs`) runs POLARIS's two print
   modules AND LODESTAR's two (`tests/lodestar/test_lodestar_print_sheets_browser.py`,
   `tests/lodestar/test_lodestar_print_guard_browser.py`), carries the `browser` job's JDK step (the sheets module has
   one Java-gated test; a skip fails the job), and requires at least **485 PASSED** = 98 + 152 + 45 + 190, in `ci.yml`
   AND in `tests/guards/test_print_marking_ci_wiring.py` `MIN_PASSED` (tree, this pull request's head: ci.yml :266-271,
   wiring test :69, the old values kept as by-name re-pin comments). Before lane P the job ran POLARIS's two modules at
   211; lane P's carry-in set 411 = 89 + 122 + 18 + 182 (R-189); PRT-B raised it to 456 = 97 + 133 + 38 + 188 (R-201; the
   frozen head 419c1e0 reads 456); WP-3's tests-only witnesses raised it to 485 ("485 passed in 679.84s", 0 skipped,
   WP3-RETURN).
7. **Sentences made true in the same change** (R-97): `_export_section()`'s Print sentence, the palette's "Print every
   slide (Edge or Chrome)", `lodestar/README.md`'s Print bullet. Default words, the operator's to change.
8. **A deck that is not held prints ONE marked sheet that says so; a failed boot fetch is asked again** (R-199, built by
   PRT-B, verified by PRT-V, R-201) — `lodestar_studio.js` and five `@media print` rules in `lodestar_studio.css`:
   - while a 2+-slide deck's slides are not held (`unloaded()`: `S.continued` has 2+ entries and `S.pages` is null,
     tree: lodestar_studio.js :750), ANY print — the browser's own (Ctrl+P / the menu) or the Print button — is the
     guard's ONE marked sheet carrying the fixed sentence `NOT_LOADED` (tree :749): "LODESTAR has not finished loading
     this deck's slides. Nothing of the deck was printed. Wait a moment, or reload the page, and print again." It is
     keyed on a body class set at `beforeprint`, so an answer landing while the dialog is open still gives that sheet;
   - a FAILED boot fetch (`!r.ok` counts as a failure) is asked again `BOOT_RETRIES` = 3 times, 1 s, 2 s, then 3 s after
     each failure (asks at 0 / 1 / 3 / 6 s, PRT-V), and once more on each press of the Print button; an ask already in
     flight is never doubled;
   - once the deck is held, every print is what it was at 96097ce, byte for byte (below).
   The Print button already WAITED for a slow answer before R-199; that wait is kept (PRT-B's restated witness (a),
   confirmed by the lead in R-201).

## What was measured (figures as the returns print them)

| Agent | Model | What |
| --- | --- | --- |
| P-B (builder) | Opus | W1-W5 (18) and W6-W12 (41) red on T, green after; 14 mutants red by name incl. mInkZone / mIdHide / mLayerHide; mPlainHide equivalent; 13 pins moved by name (R-173) |
| P-V1 (first verifier) | **Opus** (Fable spent: ADR-0564's Fable first verifier NOT met) | the built archive under python3.10 -I in the REAL dialog, 47 runs, 0 flakes, every sheet marked whole; D7 select-all not offered -> whole deck marked; the two scripting-off partial rows one blank unmarked sheet (the disclosed limit) (R-173) |
| P-FIX1 / P-RV1 | Sonnet / Opus | 24 hostile-display witnesses; vForceLayer / vForceId red by name; P-RV1: vForcePlain NOT equivalent (12 of 12 rows print one blank unmarked sheet under `body>*{position:absolute!important;top:-300in!important}`) (R-181) |
| P-FIX2 / P-RV2 | Sonnet / Opus | 18 position witnesses; vForcePlain / vPos red by name (12 behavioural each); P-RV2 PRODUCT-1: `body *{display:none!important}` / `body *{position:absolute…}` print ONE BLANK UNMARKED guard sheet on T — latent, ruled BUILD (R-182) |
| P-FIX3 / P-RV3 | Opus / Opus | the children's force; 67 of 67 new witnesses behavioural reds on the pre-fix tree ("the sheet reads ''"); P-RV3's own mutator, 38 mutants: every one red by name but 2 equivalent with printed reasons; real dialog: pre-fix archive 5 of 5 hostile rows one blank unmarked sheet (P-FIX3), the fixed archive's same row marked twice (P-RV3) (session19 P-FIX3 / P-RV3 RETURNs) |
| P-V2 (second verifier) | **Fable** | 0 PRODUCT; TEETH-CI, TEETH-2, TEXT-1/2/B, NOTES 1-6 (R-186) |
| P-FIX4 / P-RV4 | Sonnet / Opus | `print-marking` runs four modules: "411 passed in 483.58s" (P-FIX4), "411 passed in 477.96s (0:07:57)" (P-RV4), 0 skipped, `--co` 89 / 122 / 18 / 182; the job's post-pytest script on "410 passed" exits 1; W13 (print-only witness) 12 witnesses + 12 twins; ci.yml mutants red by name (R-189) |
| A185's blind round 2 (duplicate) | Fable / Opus | lane P: 0 PRODUCT, floor 397 there vs 411 here — different TEETH-2 witnesses (R-190) |
| Lead (carry-in d02bbcb) | — | `git apply -3` clean; pyz 1,962,306 B / 60 members; 9 of 9 installers pin 163d1942; CI on d02bbcb 12 of 12 success at 02:48Z (R-191, R-192) |
| WP2-B / WP2-A (stage E's LAW 1 print rows) | Sonnet / Sonnet | P-1 (`test_mutation_an_app_that_takes_no_pointer_is_named_on_screen`, scrNoLink "6 failed"), P-6 (the harness's `emulate_media(media=None)` left print media: witness red on T before the harness fix, `media="null"` after — a TEST-HARNESS defect, R-195), E-12-F3 (the sheets are landscape by the page's own rule: portrait mutant "3 failed"), E-01-F1 (the Chromium version compared as a number: m12 "4 failed, 7 passed"), E-01-F2 (an exception keeps the guard: m5 "3 failed, 8 passed"), JOIN-1 (the bars print black on white in every theme: "8 failed" on each ink / ground mutant) (WP2-A / WP2-B RETURNs) |
| WP2-RV (re-verify of those rows) | Opus | each row WITNESSED with its own extra mutant red by name; NOTE: the landscape witness [pair] red once on T in a combined run ("Letter: prints 1 sheets, not 3") (WP2-RV RETURN) |
| CI on aba695c | — | `print-marking` "1 failed, 444 passed": `test_the_sheets_the_page_prints_are_landscape_by_its_own_rule[pair]` "Letter: prints 1 sheets, not 3"; the `browser` job: 1,796 passed and the same one failed (R-198, R-199) |
| PW-DIAG (investigator) | Opus | the mechanism: `window.LSStudio` is set before the boot answer lands; `printPages()` with `S.pages` null builds no deck sheets; a 150 ms delay of the answer reproduces CI's exact signature (Letter only, A4 clean, [pair] only); Compare's `/api/state` ~10x Timeline's; the one sheet is MARKED, slide 1 of 3 (PW-DIAG RETURN) |
| PW-CHECK (adversarial check) | **Fable** | the diagnosis SURVIVED three forcing methods of its own: a server-side hold of 150 ms gives CI's line; machine load alone (8 busy processes, 4 cores), unforced full Chrome: 12 of 15 runs red with CI's exact line; renderer-only throttling makes the race LESS likely (x1 `[3,0,0,0,3,3,3,0,3,0]`, x6 all `3`); warm `/api/state` on a Compare 56-69 ms at 130 rows, 494-506 ms at 1,000, 855-923 ms at 2,000; with the test fix 65 tests that had printed an unheld deck page now print held ones (143 deck prints by 77 tests, 0 unheld) (PW-CHECK RETURN) |
| Lead (96097ce, tests only) | — | `open_page` waits until the boot fetch has settled (the predicate `test_lodestar_page_space_browser.py` already used); red -> green under the forced delay; 20 of 20 green three ways (R-199) |
| PRT-B (builder) | Opus | STEP 1 reproduced on pristine 96097ce (delayed / lost answer, both print paths); 54 of 54 premise checks of an in-memory prototype; W15 (11 tests) — 10 red on T first; mutants m1 9 failed, m2 7, m2b 1, m3 4, m3b 2, m4 10, m5 7, m6 2; the four print-marking modules "456 passed, 0 skipped" (97 + 133 + 38 + 188; 96097ce held 445); held decks: 28 of 28 PDFs identical to 96097ce's (PRT-B RETURN) |
| PRT-V (verifier, LAW 1) | **Fable** | 0 PRODUCT. 656 headless PDFs + 176 through the real print pipeline (full Chrome headed, `--kiosk-printing`) + 12 by a real Ctrl+P through the X server + 96 in guard mode: 0 faults; red first on a pristine copy of 96097ce: 72 faults of 82 PDFs. Held decks 75 of 75 PDFs byte-identical (dates and trailer ID blanked) incl. a 1,000-row Compare (17 slides). The answer landing during an open Ctrl+P dialog: the not-loaded sheet, the next print the 3 sheets. Ink on a 150-dpi raster: the sentence 18.48 : 1, strips 10.37 (CUI) / 5.48 (Unclassified). Retry: 4 asks at 0 / 1.03 / 3.03 / 6.03 s, then none. Screen pixel-identical (24 of 24). 46 mutants: 29 of its 42 red by name in W15; 9 survive W15 and are red in its own witnesses (T1-T8 below); 3.13 == 3.10 on the rebuilt archive (13 of 13 rows) (PRT-V RETURN) |
| Lead (the freeze head 419c1e0) | — | 96097ce + PRT + PRT-V's TEXT 3 (a JS comment: the retries' spacing, comment only, `node --check` ok); LODESTAR.pyz 2,016,613 B, sha256 `4f34c4f2…cf1b`, "LODESTAR 2.5.0"; 9 of 9 installers pin 163d1942 (R-201); local gate statics clean, 3,958 passed, 2 skipped (`session20/test-build/TEST-BUILD.md`); CI on 419c1e0 read off the check-runs API 2026-12-18 16:27Z (the writer): `print marking (Law 1, every sheet)` success, 7 of 11 check runs success, 4 still running; read again 17:26Z (the ADRs' verifier): 9 of 11 success, `test (3.11)` / `test (3.13)` still running. CI's final word is read off the pull request, not here |
| WP-3 (tests only, after the freeze) | not recorded | PRT-V's T1-T8 each WITNESSED, its mutant red by name (J1d / J1a, J4 / C6, C2c, C5d, C3b, J14 / J18 / J18b, J20b); P-2, P-3 (a `::`-narrowed node id now red), P-4 (printguard the first script of every head), P-6's POLARIS twins, WL-1, WL-2 (+16 hostile-class ids); the four modules "485 passed in 679.84s", 0 skipped; ci.yml at 484 / 456 and `MIN_PASSED` at 486 each red by name; 0 PRODUCT (WP3-RETURN). Not yet run on CI: their first run is the push that carries them |
| DELIVERY-PROBE (stand-in for the operator) | not recorded (no ruling names it; its RETURN does not say) | the hand-over zip's archive (sha256 = the frozen one), 3.13 and 3.10: Compare printed 2 sheets with 2 CUI bars each, Unclassified when switched; `/api/state` aborted or held -> 1 sheet with 2 bars and the `NOT_LOADED` words; released -> 2 sheets (DELIVERY-PROBE RETURN §5) |

## What fell (QC-3)

- **N1 "the studio scrolls"** FELL: LODESTAR's document never scrolls; this ADR does not claim ADR-0568's scroll fix for
  LODESTAR (DESIGN-P-v3 §2.1).
- **"Selection only" is one shape** FELL as worded: it is three shapes (Ctrl+A, a sentence, a text box) and one of them
  (scripting off, a partial selection) stays open (DESIGN-P-v3 §2.2; disclosed below).
- **v2's witness 4 "every recovered part equal to today's"** FELL as worded: the deck's sheet is now the page area, so
  every line of a deck sheet moves (bottom strip baseline 549.0 -> 577.5 pt on Letter). Restated: the same words, in the
  same order, on the same K sheets (Q-d).
- **The one-line marking reader** FELL: it reads a WRAPPED strip as unmarked (A6 150 %, A5 200 %, A6 200 %); the
  witnesses join the lines inside a strip's own band (Q-e).
- **"The pins that move are v2's eleven"** FELL: a twelfth (the pyz static census's "LODESTAR's own"), moved by name to an
  exact list naming `printguard.js` (Q-h).
- **R-168's reading** ("a select-all prints no unmarked content") SURVIVED its executed refutation (K = 1 and K = 3, T and
  the build).
- **"vForcePlain is equivalent"** (P-FIX1, on display only) FELL to P-RV1's position shapes (R-181).
- **"The guard is as strong as its POLARIS twin"** FELL to P-RV2's `body *` shapes (R-182): fixed in loop 3.
- **THE LEAD'S ERROR (R-198 -> R-199): "printed before the slides were held" was refuted by the wrong instrument.** The
  lead's refutation throttled the RENDERER's CPU; the answer comes from the in-process Python server, which throttling
  does not slow, so the check could not refute the claim (QC-1's last bullet). The hypothesis stood; PW-DIAG and
  PW-CHECK proved it.
- **WP2-RV's "the 'deck not yet laid out' race is REFUTED by a CDP-throttled probe"** FELL with it (the same instrument).
- **PW-DIAG's "`test_mutation_a_strip_without_its_print_colour_rule_is_named[deck]` passes by accident"** FELL to
  PW-CHECK: it FAILS under the delay; seven tests fail, not six.
- **PRT-B's witness (a) "a BUTTON print during the delay prints ONE sheet"** FELL as worded: the button already waits and
  then prints K sheets; restated (nothing during the delay, K sheets after), confirmed by PRT-V and the lead (R-201).
- **The floor lagged** (PRT-V NOTE 4): 96097ce held 445 tests against a floor of 411 — "raise the floor with the
  modules" was not done by the changes that added 34. It was 456 = 456 at the frozen head, and WP-3 raised it with its
  own 29 tests: 485 = 485 (WP3-RETURN).
- **THE LEAD'S ERROR (R-191): the lead changed the repository under the gate it was running.** At lane P's carry-in the
  lead's own `git fetch --depth 1 origin 163d1942…` made 163d1942 a graft boundary, and three converter-pin guard tests
  went red in that gate — the guard was RIGHT, the instrument had been changed under it; re-fetched with `--depth 2`, 3
  passed. (The same class, a `git reset` under a running gate, recurred at DD's carry-in: ADR-0571, R-193.)
- **THE LEAD'S ERROR (R-190): lane P's loop 4 ran twice.** Session 20 re-ran the whole of round 2 while A185's container
  was still alive and finishing the same round (about 2.1 M subagent tokens of duplicate work). The two blind runs agreed
  on lane P (0 PRODUCT) and chose different TEETH-2 witnesses (floor 397 there, 411 here); this tree carries session 20's.
- **PRT-B's "+56 / -10"** — `git diff --numstat` says +46 / -10 (JS +36 / -10, CSS +10) (PRT-V NOTE 7).

## DISCLOSED LIMITS (accepted, not built)

1. **Scripting off + a PARTIAL selection + "Selection only"** prints ONE BLANK UNMARKED sheet (Chrome's own header /
   footer only; nothing of the slide). No script can clear the selection; `@media (scripting:none){user-select:none}`
   cannot stop a text box's selection (DESIGN-P-v3 §2.2 row 6). In the README.
2. **A selection made inside a slide-title box survives the print** (it is back after; the box is not offered): P-RV1
   NOTE-A, re-measured by P-V2. In the README.
3. **A6 at 200 % with a very long Compare source line** can cut the bottom strip's second line (R-100 Q8; the operator
   does not print on postcard / 4x6 paper, R-170 "1. No"). In the README.
4. **"ONE sheet" is two sheets on small paper at high scale.** The guard's notice sheet: two sheets on A6 from 140 %; the
   nothing-to-print sheet: from 150 % on A6 (at A6 150 % its bottom strip is split across the break, P-V2 NOTE-1); the
   NOT-LOADED sheet: two sheets on A5 at 200 % and on A6 from 140 %, each carrying ONE strip, and at A6 200 % the
   sentence itself is split (PRT-V TEXT 2, R-201). Content-free: no deck text is on either sheet.
5. **Where R-70's class stops** (P-RV2 NOTE-B, P-RV3 NOTE-1, P-V2 NOTE-2; POLARIS identical): a page print rule above the
   guard's specificity — `visibility:hidden!important` at higher specificity; (0,5,2)+ on the nothing-to-print sheet (six
   classes, no id, are enough) — or an `!important` (0,0,1)/(0,0,2) rule on a property the guard does not force
   (transform, margin, opacity, height + overflow, content-visibility, font-size 0, clip-path, filter, break-before/after)
   blanks or splits the guard's sheet. No LODESTAR page rule reaches any of them today; no deck text reaches paper in any.
6. **After the three retries, only the Print BUTTON asks again** (R-201, PRT-V NOTE 1): with the answer healed after the
   retries were spent, three of the browser's own prints over 9 s were all the not-loaded sheet with 0 asks; the button
   then loaded the deck with 1 ask. In that state "Wait a moment" on the sheet does not help; "reload the page" does.
7. **An answer that never comes leaves the Print button waiting without limit** (R-201; unchanged from 96097ce, measured
   on both by PRT-V). The browser's own print is then the not-loaded sheet.
8. **A page whose session changed under it** (its list replaced from another window before the answer landed) prints the
   not-loaded sheet for as long as it stays open (1 ask per press of Print); before R-199 it printed the stale slide 1.
   Reload fixes it (PRT-V NOTE 2).
9. **Measured in Chromium 158.0.8127.88 locally** (Save as PDF; the real dialog and kiosk printing under Xvfb; a real
   Ctrl+P through the X server). CI runs the gate on **Chrome for Testing 160.0.8195.19 under playwright 1.66.0**
   (PW-DIAG, read off CI's log) — the PRT witnesses' first CI run is 419c1e0's (its `print-marking` job read success at
   17:26Z; WP-3's witnesses have not run on CI). A printer's own margins (P11), Chrome /
   Edge stable (P12), a hand-driven dialog in which a setting is changed after the answer lands, and real Firefox /
   Safari (non-Chromium simulated) were not tried. In the README.
10. **The POLARIS twin has no position force** (R-182 NOTE-1): `body>*{position:absolute!important;top:-300in!important}`
    blanks POLARIS's /help and /launch guard sheet. Latent; POLARIS's item after 2.5.0 (POLARIS is paused, R-142).
11. **ADR-0564's routing** (as run): P-V1 (first verifier) ran on Opus (Fable spent until 2026-12-17 05:00Z); the second
    verifier P-V2 ran on Fable; PRT-V (the first verifier of R-199's LAW 1 change) ran on Fable; by the lead's stopping
    rule (R-200) no second verifier ran on PRT before the cut.
12. **PRT-V's eight TEETH** (R-201; tests only, no archive byte): T1 a TWO-slide deck unheld is unwitnessed (every W15
    fixture is K = 3); T2 / T3 guard mode unheld; T4-T6 the not-loaded sheet's position / visibility force (LAW 1 force,
    unreachable on LODESTAR's own stylesheets today: the only `!important` `position` / `visibility` declarations there
    are the guard's own); T7 a not-OK answer's retry; T8 one-slide pages stay quiet. Ruled into WP-3, with PRT-V's own
    witnesses, BEFORE the merge; open at the frozen head, WITNESSED by WP-3 (tests only, no archive byte; each mutant red
    by name, WP3-RETURN). WP-3 ran its mutants against its new tests, not the whole suite.
13. **WP-3's deferrals** (WP3-RETURN): P-5 — of the guard's redundant declarations g5, g6a, g6b and g8b were MEASURED
    equivalent; s1, s2, s5 and g4a-d were not re-run (P-V2's measurement alone): UNVERIFIED, stage-E backlog. The ci.yml
    floor's error TEXT ("fewer than its 485") is pinned by no test (cosmetic).

## Default words, the operator's to change

- `NOT_LOADED` (`lodestar_studio.js`): "LODESTAR has not finished loading this deck's slides. Nothing of the deck was
  printed. Wait a moment, or reload the page, and print again." (R-199)
- `PRINT_NOTHING`: "Nothing on this page prints. Load a list or a schedule, then print its slides." (R-100 Q5)
- `_export_section()`: "… Print makes a page for each slide in Microsoft Edge or Google Chrome (another browser prints one
  page that says it cannot mark every page); a PDF saved from the Print dialog cannot be restored."
- The palette label "Print every slide (Edge or Chrome)".
- `lodestar/README.md`'s Print bullet and its limits (Q-i; the not-loaded sheet is WP-4's, R-201 TEXT 1).
- (`PRINT_GUARD_NOTICE` is POLARIS's sentence, held equal by a test — changing it changes both programs.)

## POLARIS behaviour changes

None from lane P: `printguard.js` is served by LODESTAR UNCHANGED (its header comment, which speaks of POLARIS only,
untouched — Q-b). The `print-marking` job now also runs LODESTAR's two modules (CI only; ~8 min on the shared build box,
P-FIX4 NOTE). The POLARIS print change that rides #738 is lane JOIN's `static/base.css` rule (ADR-0575, "Lane JOIN").

## Consequences

- LODESTAR.pyz gains one member (60): `printguard.js` (tree: 60 members at 419c1e0).
- ADR-0568's HANDOFF sentence "job `print-marking` runs ONLY the two print modules … needs 211" lives VERBATIM in
  HANDOFF-ARCHIVE.md (ADR-0568's archived section) and is not edited there; the state documents written at the close-out
  say four modules / 485.
- `tests/lodestar/test_lodestar_print_sheets_browser.py` gains W15 (11 tests) and its `open_page` waits for the boot
  fetch (96097ce); WP-2 added the P-1 / P-6 / E-12-F3 witnesses there and in the guard modules; WP-3 added PRT-V's T1-T8
  and the P-2 … P-6 / WL-1 / WL-2 witnesses (WP3-RETURN).
- Stage E backlog for this lane: `session20/stageF/STAGE-E-BACKLOG.md` P-1 … P-9 (P-1 and P-6 witnessed by WP-2; P-2,
  P-3, P-4 and PRT-V's T1-T8 by WP-3; P-5 partly, limit 13).

## UNVERIFIED

- GitHub's runner's need for the JDK step and the job's runtime there (P-RV4); WP-3's witnesses on CI's Chrome 160 (the
  PRT witnesses passed there in 419c1e0's `print-marking` job, read 17:26Z; CI's final word is read off the pull
  request); real non-Chromium browsers; Chrome / Edge stable; a real printer; a hand-driven print dialog whose settings
  change after the answer lands (PRT-V).
- That this is what happened on CI's runner (PW-CHECK: the log carries no timestamp for the boot answer; a CI run that
  prints `LSStudio.state().pages` before each print would settle it).
- Windows and macOS: the print path was not run there (no host); the operator's test is the first.
