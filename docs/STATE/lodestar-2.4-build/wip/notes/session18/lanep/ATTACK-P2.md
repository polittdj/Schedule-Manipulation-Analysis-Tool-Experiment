# ATTACK-P2 — DESIGN-P-v2 re-attacked on #738 today (lane P round 2, STEP 1; P-A2, Opus 5.5)

Attacker P-A2 (Opus 5.5; every agent Opus 5.5, Fable spent until 2026-12-17 05:00Z), session 18, lead A184.
T = `$B/wt/P` (detached `ba09ff5` = #738's head `35bb85e` + notes; read-only, untouched). Every number below was printed by a
command I ran in this container, with the command and log named; my notes `$B/notes/P-A2.md` carry each one as it came.
Scratch (GONE with the container unless the lead commits it): `$B/scratch/P-A2/` (the proto copy, the logs, the PDFs).
Kept for the lead: `$B/lanep/dlg2/` (the dialog harness, the readers, the batteries' drivers) and
`$B/lanep/P-v2-on-ba09ff5.patch`. Every earlier agent's probe (`dlg/*.py`, `make_proto_v2.py`) is GONE: every
measurement here is re-created from its description and re-run, or is marked "carried, not re-run".

## 0. Method

- **The real dialog** (`$B/lanep/dlg2/`): full Chromium `/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` (Chrome for
  Testing 158.0.8127.88) headed under `xvfb-run -a -s "-screen 0 1500x1000x24"`, R-98's flags, a fresh HOME (profile and
  Downloads) per run. The print is opened by `window.print()` (from a task), by the studio's own Print button
  (`#lsPrint`), or by a REAL Ctrl+P on the X display (XTEST; no page script). The dialog (`chrome://print/`) is reached
  through Playwright's browser-level CDP session (`Target.attachToTarget`, flatten false); paper, margins and scale are
  set through the dialog's OWN `<select>`s (value + bubbling `change`; the scale through "Custom" and its number box,
  `input` + `change`), checkboxes by a click; the dialog's MODEL is read back at Save (`ticket`: margins, media,
  scaling, headerFooter, selectionOnly, sheets) and printed with every run; Save clicked; the GTK chooser accepted by
  an XTEST Return. Reader (`reader.py`, independent of Chromium and of the page): `pdftotext -bbox` (a marking line
  counts only when it lies WHOLLY on the sheet) + `pdftoppm` 40 dpi raster bands of the strips' own colours (#502b85,
  #007a33); `summ.py` calls a sheet WHOLE when it has 2 marking lines on it, 2 bands each >= 80 % of the run's tallest
  (a strip clipped at the foot is shorter) and, for a slide sheet, 1 source line.
- **PROVEN RED FIRST** (step 6): a hand-made static page, `dlg2/redpage/fixed.html` (two `position:fixed` bars, 400
  rows), Letter, the dialog's selects (`run_red.py`): scroll 0, None -> 13 sheets, bottom bar text [1 x 13], blue bands
  [1 x 13]; **scrolled 1400 px, None -> 13 sheets, bottom text [0 x 13], blue bands [0 x 13], `sheets_no_bottom`
  1..13**; scrolled 1400 px, Default (headers/footers on) -> 14 sheets, the bottom bar lost on 1..14 too (ADR-0568 said
  "Default not affected" on `/analysis`; on this page it is). The harness SEES ADR-0568's clip.
- **The CI-shaped route** (`dlg2/pdfmatrix.py`): the headless shell (`chrome_kwargs()`), `beforeprint` dispatched under
  print media, `page.pdf` at explicit landscape sizes and scales, read by the REPO's std-lib `_Paper`
  (`tests/web/test_cui_marking_every_sheet_browser.py:128`) — marking lines per sheet, strip fills, source lines, and
  each marking's ink AS PRINTED (`_composite`, `_contrast`).
- **States** (`dlg2/lsrun.py`, a `LodestarServer` from the tree under test in the driver's process; the import trap
  proved: `schedule_forensics.__file__` under T / under the proto): `example` (the page's own example button, K = 1),
  `k3` (the 130-row list, K = 3), `mpp` / `mpp1` = **the committed twin `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp`
  through the REAL upload door** (`#lsFile`; the vendored converter db634566… named on the card), then the page's own
  fields form: swimlane Text9 "IPT/ SUB", include Flag9 "Handoff" -> **K = 2** (163 activities, 22 milestones, 6 lanes)
  or Flag7 -> K = 1 (67 activities), `compare` (the example pair), `empty`.
- **The prototype** (step 5): `$B/scratch/P-A2/proto` = `cp -r T` (its `.git` file removed), DESIGN-P-v2 §4 re-created
  from its WORDS by `$B/scratch/P-A2/make_proto_v2b.py` (4.1, 4.3, 4.4's three sentences); archive rebuilt in the copy
  (`wrote lodestar/LODESTAR.pyz (1,960,368 bytes, 60 members)`); `node --check` clean. Patch:
  **`$B/lanep/P-v2-on-ba09ff5.patch`** (7 files; `git -C T apply --check` clean; the `.pyz` is NOT in it — rebuild after
  applying). Not prototyped: v2 4.4's README "limits line" (P3's docs).
- **Concurrency, named:** my dialog chains ran beside the lead's other chain and, at times, beside one headless pytest
  of mine (STAGE-RULES: one pytest and one browser at a time). The one driver timeout (the button route) was a DRIVER
  defect, fixed and re-run; no dialog "Print preview failed." flake in 0 of ~150 runs.

## 1. RE-ANCHOR (step 1)

`git -C T diff c664873d HEAD --stat -- <the nine paths>` -> `lodestar/README.md 6`, `lodestar/server.py 60`,
`web/lodestar_shell.py 2`, `web/lodestar_studio.py 123`, `web/static/printguard.js 55` (5 files, +224 / -22).
**Unchanged:** `lodestar_studio.css`, `lodestar_studio.js`, `lodestar_launch.py`, `tools/lodestar/build_lodestar.py`.
Read hunk by hunk: none touches LODESTAR's print CSS / JS, `STATIC_ASSETS`'s entries or `MODULES` (server.py: lane S's
GET gate and lane X's workbook marking; shell: lane X's switch title; studio.py: C' / RS notices and lane X's tour
sentence; README: lane X's marking sentence; printguard.js: ADR-0568's scroll and selection blocks).

| v2 §4 seam | on T (found by name) | as described? |
| --- | --- | --- |
| 4.1 `.ls-print-page{height:7.3in;…}` | `lodestar_studio.css:523` (comment :518-519; K = 1 zone `position:fixed;inset:0` :511; `.ls-root` fixed :507; `body.ls-app *{visibility:hidden}` :509) | YES, same lines |
| 4.1 `printPages()` / `paintMarks()` | `lodestar_studio.js:740-767` / `:354-359`; listeners `:768-769` | YES |
| 4.3 `STATIC_ASSETS` | `lodestar/server.py:209` (was :201); its comment "none of Polaris²'s" `:203-208` (was :195-199) | YES, moved +8 |
| 4.3 `static_assets()` | `build_lodestar.py:92` reads the dict literal by `ast` | YES (no list of its own) |
| 4.3 `_HEAD` (first script) | `lodestar_shell.py:61-66` (`lodestar_view.js` :63) | YES |
| 4.3 `mark_bar` / `_MARKING_COLOURS` / `marking()` | `:94-101` / `:77` / `:68-70` | YES |
| 4.3 `frame()` insertion | `:299` `f"{overlays()}</div>{data}{tail}</body></html>"` | YES |
| 4.3 launch head / import / `.ls-root` end | `lodestar_launch.py:161` (`lodestar_view.js`; then `{boot}` :162, `lodestar_launch.js` :163) / `:27-35` / `:217-218` | YES |
| 4.3 `render()` repaints `[data-ls-mark]` | `lodestar_studio.js:240-244` (text, background, colour; never the class) | YES |
| 4.3 notice source | `chrome.py:1329-1332` `_PRINT_GUARD_NOTICE` | YES |
| 4.3 stopped page | `lodestar_shell.py:333` `stopped_page()`, its markup `:359-371` | YES |
| 4.4 studio sentence | `lodestar_studio.py:2061-2062` (was :1949-1950), pinned by `test_lodestar_deck_studio.py:191-195` `NEW_FINE` | YES, moved +112 |
| 4.4 palette label | `lodestar_studio.js:798` "Print every slide as PDF" | YES |
| 4.4 README | `lodestar/README.md:106-107` (was :105-106) "**Print** prints the slide alone, with its marking, for paper." | YES, moved +1 |
| 4.4 test text | `test_lodestar_progress_page.py:1661` (7.3 in), `:1696` (`paper != "A6"`), `:1732` (under-the-foot comment) | YES |
| §7 pins | launch `:66` / `:141` / `:154`; server `:477-481`; pyz `:514` / `:590` / `:638`; deck `:40-43`; hygiene `:202-203`; `_Paper` `:128` (was :126) | YES |

**printguard.js on T, read whole (88 lines, three IIFEs):** (1) the brand guard: `Chromium` >= 131
(`FIRST_WITH_MARGIN_BOXES`) in `userAgentData.brands` sets `html.sf-print-marks`, anything else / an exception leaves it;
(2) ADR-0568 "print from the top": on `beforeprint` remember `window.scrollX/Y` and `scrollTo(0,0)` if either is not 0, on
`afterprint` scroll back — **the WINDOW only**; (3) ADR-0568 "no Selection only": on `beforeprint`
`getSelection().removeAllRanges()`, not given back. Its header comment speaks only of POLARIS ("Every printed sheet of a
POLARIS page … base.css … margin boxes … from Chromium 131").

## 2. RED TODAY on T (step 2) — every witness the build needs starts red

| Witness | Route | Printed on T |
| --- | --- | --- |
| E-04-F1, a list deck K = 3 | page.pdf + `_Paper` (`pm-T-deck.log`) | Letter / A4 100 OK; **A5, Executive, B5, Statement 100, Letter 120 / 130, A4 110: 7 sheets, marking [1,0,2,0,2,0,1]**; **Letter 106 / 110, A4 103: 6 sheets, [1,1,1,1,1,1], source alternating**; A6 100 8 sheets, A6 200 14 sheets |
| E-04-F1, a SCHEDULE deck K = 2 (the twin through `#lsFile`) | the same | Letter / A4 100 OK; **A5, Executive, B5, Statement, Letter 120 / 130, A4 110: 5 sheets [1,0,2,0,1]; Letter 106 / 110, A4 103: 4 sheets [1,1,1,1]** — v2's P3 "a schedule's deck UNVERIFIED" is now MEASURED red |
| the same, real dialog | `run_ls.py` (`T-red.log`) | k3 A5 None: 7 sheets, marking [1,0,1,0,1,0,1]; **mpp A5 None: 5 sheets [1,0,1,0,1]; mpp Letter 130 % None: 5 sheets [1,0,1,0,1]** |
| the launch page / an empty studio print ONE UNMARKED sheet | page.pdf: `/launch`, empty `/onepager`, empty `/onepager-compare`, Letter and A4 | 1 sheet, marking [0], strips [0], lines [0] (every case) |
| the same, real dialog | `T-red.log` | `/launch` Letter Default: 1 sheet, marking 0, bands 0; empty `/onepager` Letter None: the same |
| a non-Chromium browser prints K sheets (no guard) | page.pdf, `delete Navigator.prototype.userAgentData` before any script | k3: 3 sheets, notice [0,0,0]; launch / empty: 1 BLANK sheet |
| the same, real dialog | `T-red.log` | k3 Letter Default: 3 sheets, notice [0,0,0] |
| E-02-F1 (no test reads a printed strip's text and ink) | grep + a mutant copy `m-e02` (print-color-adjust removed from `.ls-print-zone .ls-print-mark` and `.ls-print-page .ls-print-mark`) | tests/lodestar read DOM styles and count `/Type /Page`; no test reads a strip on the paper. On the mutant the strips print at **2.3:1** on white paper (`_Paper`, backgrounds off; T 10.37:1 at 8.25 pt on #502b85) and the existing print tests PASS: deck + studio `-k "print_gives or print_is_the_slide_alone or frame_left_in_the_print or credit_left"` **6 passed**; progress_page `-k "each_printed_sheet or sheet_without_its_source or source_line_longer or law_1_a_file"` **9 passed** |

## 3. THE FOUR LESSONS OF ADR-0568, MEASURED FOR LODESTAR (step 3)

**N1 SCROLL OFFSET — SURVIVED: no LODESTAR print shape is clipped; but the premise "the studio scrolls" FELL.**
- The premise the brief names ("the studio scrolled to 0, ~300 px, ~1400 px and to the bottom") does not exist in
  LODESTAR: **its DOCUMENT never scrolls.** `lodestar_studio.css:98` `html,body{height:100%}`, `:102` `.ls-root{height:100vh;
  overflow:hidden}`; the scroll lives in `.ls-main` (`overflow:auto`, `:140`) and `.ls-rail` (`:141`). Measured
  (`probe_scroll.py`, `probe_scroll2.py`): the studio at 1440x900, 800x400, 360x640, 1440x300, Compare and the launch page:
  document scroll size == the viewport; `window.scrollTo(5000,5000)` and `scrollIntoView()` on EVERY element ->
  `scrollX/Y 0, 0`. So `printguard.js`'s "print from the top" (window only) is a NO-OP on LODESTAR.
- The inner scrollers, real dialog, T (`T-n1-*.log`, 48 runs) — the K = 1 fixed zone (example, the twin with Flag7) and
  the decks (k3, the twin with Flag9 K = 2), Letter and A4, None at `.ls-main` 0 / 218-300 / bottom (218-464), Minimum
  and Default at the bottom, a 1440x500 viewport (`.ls-main` 618-864), the rail at its bottom (1807-2505 px): **48 of 48
  WHOLE** (every sheet: 2 marking lines on the sheet, 2 bands of equal height, 1 source line; after the print the inner
  scroll is where it was). The proto (`P-n1-*.log`, 24 runs, the same states): **24 of 24 WHOLE.**
- Positive control, the document FORCED to scroll (a served-CSS mutant, in memory: `html,body` height auto, `.ls-root`
  min-height 300vh), the window at 1400 px (read back 1400): T 8 of 8 WHOLE (example, k3; None, Default); the proto
  8 of 8 WHOLE and the window given back to 1400 after the print (printguard's restore, measured). With `.ls-root`'s
  print rule (`:507`, the root out of the flow) ALSO removed: example K = 1 prints 3 sheets — the slide REPEATED, each
  whole (`T-pos2.log`) — the duplicate `:507` exists to stop, never a clip. The harness reading these runs SEES the
  clip on `fixed.html` (section 0). Conclusion: ADR-0568's clip needs a fixed layer in a document that is many sheets
  tall at print time; LODESTAR's print is one fixed zone in a one-sheet document (K = 1) or in-flow sheets (K >= 2).
- Listener order (`probe_order.py`, the proto, every page): `beforeprint printguard.js (scroll)`, `afterprint
  printguard.js (scroll back)`, `beforeprint printguard.js (selection)`, `beforeprint lodestar_studio.js (printPages)`,
  `afterprint lodestar_studio.js (noPrintPages)` — printguard first (first script in the head; LODESTAR's at the end of
  the body). On `afterprint` printguard's restore runs before `noPrintPages`; with nothing moved it does nothing.

**N2 FULL SCREEN — MOOT.** `grep -ci fullscreen` over the 7 LODESTAR scripts / sheets in `STATIC_ASSETS`: 0 in each.
LODESTAR's "full screen" is its own overlay `#lsFull` (a `hidden` attribute), not the Fullscreen API's top layer.

**N3 SIZE — no effect, measured.** No CSS-zoom control in LODESTAR (`grep -i zoom` over its assets: one comment word,
`lodestar_studio.css:361`). The BROWSER's zoom, 4 real Ctrl+= presses (devicePixelRatio 1.75, window 823x514 CSS px),
real dialog, example and k3 at Letter None and Default: T 1 / 3 sheets marked, src 1 — the same as at 100 %; the proto
the same (`T-zs.log`, `P-zs.log`). The K = 1 zone and the deck sheets are sized by the page area, not the window.

**N4 SELECTION ONLY — a LAW 1 defect on T AND on `main` (an unmarked, blank sheet), closed by the prototype's `printguard.js`.**
- T, text selected in the studio (`#lsTakeaway`) and a REAL Ctrl+P: the dialog OFFERS "Selection only" (the ticket at
  Save: `selectionOnly: true`) and prints **ONE sheet with NO marking** (example and k3, Letter Default: mk [0], bands
  0) — blank but for Chrome's own header and footer ("12/12/26, 3:25 PM  Timeline — LODESTAR", "127.0.0.1:35251/onepager
  1/1"; looked at). No schedule content reaches it: the selection is in an area LODESTAR hides in print
  (`body.ls-app *{visibility:hidden}`), and the slide's text cannot be selected (`.lss{user-select:none}`,
  `lodestar_studio.css:364`; a Range over `#lsSlide svg text` -> "" — `T-sel3.log`). Through `window.print()` the box is
  not offered (ticket false) and the page prints marked. Same class as the launch page's unmarked sheet.
- The proto: the same selection and Ctrl+P -> `selectionOnly: false` (cleared on `beforeprint`; the box not offered),
  the whole print marked (example 1 sheet, k3 3 sheets, 2 + 2 + 1); after the print the selection is gone (length 0 —
  printguard does not give it back: a user-visible change ADR-0568 names; LODESTAR's ADR must name it too).

**N5 `printguard.js` AS IT IS NOW, for LODESTAR** (read whole, section 1; every behaviour measured):
| behaviour | for LODESTAR | measured |
| --- | --- | --- |
| brand rule, Chromium >= 131 sets `html.sf-print-marks` | right, merely conservative (the 131 floor is POLARIS's margin-box version; LODESTAR needs none) | P5: 12 lists, 0 mismatches; `>= 0` mutant 1; headed and headless Chromium 158 `lifted True` on every proto page |
| the class name | v2's CSS keys on it | the guard runs (section 4, P6 / P10) |
| scroll save / restore (window) | a NO-OP: the window never scrolls | N1; with a forced scroll it scrolls to 0 and back (P-pos: 1400 after) |
| scroll restore racing `noPrintPages` on `afterprint` | no race: printguard's listener runs first and moves nothing | listener order (N1) |
| selection clear | closes N4 | N4 |
| selection not restored | a user-visible change | N4 |
| its header comment | speaks only of POLARIS ("a POLARIS page … base.css … margin boxes") — FALSE as a description of why LODESTAR loads it | read; a TEXT item (section 7) |
| CSP / console | 0 violations, 0 errors on T and the proto | `probe_order.py` |

**N6 rule B's ink split is POLARIS-only — CONFIRMED.** Every request a browser makes for LODESTAR's pages (launch, the
empty studio, a deck, Compare with the example pair, `beforeprint` dispatched; `census_assets.py`): T 16 static files,
the proto 17 (+ `static/printguard.js`); `base.css` / `app.css` requested: none on either. No LODESTAR module or asset
names them (grep: 0).

## 4. v2's PREMISE TABLE, RE-JUDGED ON T (step 4)

The code of every premise below is UNMOVED on T (section 1), but every one of v2's measurements lived in a scratch that
is GONE: each was re-run here unless it says "carried".

| # | premise | verdict | the printed line it stands on now |
| --- | --- | --- | --- |
| P1 | `100vh` in print = the page area after the dialog's margins and scale: one sheet = one slide | **SURVIVED** (re-run) | real dialog on the proto (`P-w11.log`): k3 AND the twin's deck (mpp, K = 2) at A5 None, A5 Minimum, Letter 130 None, A4 110 Default, Legal None, Letter 106 Default, A4 103 None -> 14 of 14 `sheets == K, mk 2, two equal bands, src 1`; page.pdf (`pm-P-deck.log`) k3 / mpp / example x 7 papers x 100-130 % -> every case K sheets, 2 + 2 + 1. Bound: A6 200 % (section 5 (a)) |
| P2 | margin boxes do not mark at Margins None (POLARIS) | **carried, not re-run** — POLARIS's own ADR-0568 measured and fixed it on `main` (three drivers); for LODESTAR moot (no margin boxes) | ADR-0568 Context |
| P3 | every LODESTAR print is bounded: in-flow strips reach every sheet; **a SCHEDULE's deck (UNVERIFIED in v2)** | **SURVIVED, schedule deck now MEASURED** | the twin through `#lsFile` (Text9 / Flag9, K = 2): T red (5 sheets [1,0,2,0,1] on A5; real dialog A5 None and Letter 130 None 5 sheets); proto green (2 sheets, 2 + 2 + 1, page.pdf 13 of 14 cases + 7 real-dialog cases). Body children on the proto: svg sprite, `#lsRoot`, `.ls-print-guard`, JSON blocks, scripts (`probe_order.py` / the guard runs: nothing in the flow before `#lsPrintPages`) |
| P4 | a class-keyed margin box goes stale on the in-page switch | **carried** (moot: no margin boxes); `render()` still never sets the class (`lodestar_studio.js:240-244`, read) | — |
| P5 | `printguard.js`'s brand rule is right for LODESTAR | **SURVIVED** (re-run on the proto archive's member, sha256 `bb0f76e8…` == src) | `node pg_brands.js` 12 lists -> `mismatches 0`; mutant `>= 0` -> `mismatches 1` (Chromium 130 lifts) |
| P6 | non-Chromium: ONE marked sheet with the notice, following the in-page switch | **SURVIVED** (re-run, simulation) | real dialog `P-guard.log`: k3, example, compare, empty studio, launch x Letter None / Default -> 1 sheet, mk 2, notice 1, src 0 (10 of 10); after the switch 1 sheet umk 2, mk 0, notice 1; page.pdf: notice line 18.48:1 at 12 pt, `lines [3]` (nothing else on the sheet). Real Firefox / Safari UNVERIFIED |
| P7 | scripting off: Ctrl+P prints the guard sheet | **SURVIVED** (re-run, real Ctrl+P through XTEST) | k3 studio and launch, Letter Default: 1 sheet, mk 2, notice 1 |
| P8 | the Google meta stops Chrome's offer; `translate="no"` alone does not | **carried, not re-run** (markup unmoved: `NO_TRANSLATE` `lodestar_shell.py:59`, launch `:158`, stopped `:360`; the operator saw it hold on Windows, R-131) | A's xlate grid (gone) |
| P9 | the pins move only by the guard's elements / v2 §7 lists every pin | **SURVIVED** (re-run whole: every tests/lodestar module, one file per run) | non-browser 1418 passed / **9 failed**, browser 1097 passed / **2 failed** = v2 §7's eleven by name, no other; the same eleven pass on T (`12 passed` incl. launch's other 3; H_CENSUS `2 passed`); H 594 -> 599, 878 -> 883, ids and sha unchanged |
| P10 | `:has()` honoured in print (the empty sheet's selector) | **SURVIVED** (re-run) | lifted, nothing to print (empty studio, launch, empty compare; real dialog Letter None and page.pdf Letter / A4): 1 sheet, mk 2, empty 1, notice 0 |
| P11 | a real printer's Minimum behaves like a small custom margin | **UNDECIDED** (no printer) | — |
| P12 | Chrome / Edge stable behave like Chrome for Testing 158 | **UNDECIDED** (no binary) | — |
| P13 | Margins Minimum marks every POLARIS sheet | **carried** (POLARIS; ADR-0568 rules it) | — |
| P14 | the notice can be legible with tokens only | **SURVIVED** (re-run) | `_Paper`, page.pdf, backgrounds off: notice and "nothing prints" sentence 18.48:1 at 12 pt; strips 10.37:1 at 8.25 pt; `test_lodestar_page_hygiene.py` (the colour census) `13 passed` on the proto |

## 5. THE PROTOTYPE AND v2's WITNESSES (step 5)

Prototype and patch: section 0. Its diff (7 files): `lodestar_studio.css` (4.1 + the guard block), `lodestar/server.py`
(`STATIC_ASSETS` + its comment), `lodestar_shell.py` (`_HEAD`, `PRINT_GUARD_NOTICE`, `PRINT_NOTHING`, `print_guard()`,
`frame()`), `lodestar_launch.py` (import, head, the guard), `lodestar_studio.py` (the sentence), `lodestar_studio.js`
(the palette label), `lodestar/README.md` (the sentence). `diff -rq T/src proto/src`: those 6 src files, no other.

| v2 §6 witness | on T | on the proto |
| --- | --- | --- |
| 1 K = 2 / 3 on A5, Executive, B5, Statement and Letter 120 / 130, A4 110, Letter 106-110, A4 103 | RED (section 2) | GREEN: page.pdf k3 and the twin's deck, every case K sheets, 2 + 2 + 1; real dialog 14 of 14 |
| 2 UNCLASSIFIED, Compare, four views | RED (`w2.py`: 10 of 10 BAD, 7 sheets) | GREEN: four views CUI + the switch to Unclassified, A5 and Letter 130: 10 of 10 (umk 2, no CUI text after the switch). **Compare K >= 2 NOT RE-RUN** (no Compare deck state built; v2 measured `compare-143` on `c664873d`) |
| 3 K = 1 every paper / scale | green | green (page.pdf 13 of 14 — A6 200 % is (a) below; real dialog) |
| 4 Letter / A4 100 %: "every recovered part equal to today's" | — | **FELL AS WORDED** (`w4.py`, `_Paper`, T vs proto): the TEXT of every sheet equal and in order, K sheets on both; but every line and fill MOVES on a deck sheet — the bottom strip's baseline 549.0 pt (T) -> 577.5 (Letter), -> 561.0 (A4); max dy 28.5 / 12.0 pt — the sheet is the page area now, not 7.3 in. The K = 1 zone: identical (dy 0) — the deck now prints exactly as one slide does. Restate: "the same words on the same sheets, K sheets" |
| 5 E-02-F1: each strip READ on the paper, its ink >= 4.5:1, backgrounds off | RED as a test (no test reads it; mutant m-e02 passes 15 print tests, section 2) | the oracle measured: 10.37:1 at 8.25 pt on #502b85, backgrounds off and on; the m-e02 mutant 2.3:1 (red by the oracle) |
| 6 non-Chromium sim -> ONE sheet | RED (k3: 3 sheets, no notice) | GREEN (P6) |
| 7 scripting off -> the guard sheet | not printed on T (no guard: a real Ctrl+P prints the page as it is) | GREEN (P7) |
| 8 lifted, nothing to print -> one sheet, 2 markings, the sentence | RED (1 unmarked sheet) | GREEN (P10) |
| 9 the notice legible, four views | — | 18.48:1 at 12 pt (the print tokens are Bright in every view; page.pdf) |
| 10 `PRINT_GUARD_NOTICE == chrome._PRINT_GUARD_NOTICE` | — | equal by construction in the proto (the strings typed from `chrome.py:1330-1331`); the test is the builder's |
| 11 `/static/printguard.js` served and byte-identical | 404 | 200, 4003 bytes; the archive member's sha256 == src's |

**§7's pin census on the proto: exactly v2's eleven, by name, no other** (section 4, P9). New numbers, printed:
`H_CENSUS` 594 -> 599 and 878 -> 883 (ids 92 / 99 and their sha unchanged; slide 143 / 194); the launch page's marking
count 2 -> 4; the archive 59 -> 60 members (`wrote lodestar/LODESTAR.pyz (1,960,368 bytes, 60 members)` — v2's
1,853,505 is stale: other lanes grew it). `test_lodestar_py310.py` `11 passed` on the proto.

(a) **The A6 200 % bound is smaller than v2 says and its witness shape matters.** With an ordinary source line the
proto's every strip at A6 200 % WRAPS to two lines ("CONTROLLED UNCLASSIFIED" / "INFORMATION • CUI", both on the
sheet — `_Paper` y 49.5 / 66.0 and 241.5 / 258.0 of 298.1; looked at), and T's K = 1 zone does the same. A reader that
wants ONE line equal to the marking (`_faults`' `texts == [want]`, my `mk` count) reads 0 markings there: a v3 witness
must join a strip's wrapped lines (or exclude A6 200 % by name). With a long source (a 300-character file name — LODESTAR
caps the line at 175 characters) A6 200 / A6 150 / A5 200 / Statement 200: K sheets, the bottom strip whole. v2's
330-character COMPARE case: NOT RE-RUN.

(b) `make_proto_v2b.py` is in `$B/lanep/dlg2/batteries/` (it re-creates the patch from v2's words on any copy of T).

## 6. THE DIALOG HARNESS — how a verifier re-runs it (step 6)

Files (the lead commits them with the notes): `$B/lanep/dlg2/cdp.py` (the CDP bridge into `chrome://print/`, XTEST
keys), `dialog.py` (`dialog_print`: opener, the dialog's own selects, the ticket read back, Save, the GTK chooser),
`reader.py` (pdftotext -bbox + raster bands), `run_red.py` + `redpage/fixed.html` (the RED proof), `lsrun.py` (a
LODESTAR server from the tree under test; states; served-asset patches in memory), `run_ls.py` (a JSON list of runs ->
one JSON line each), `summ.py` (the per-sheet verdict), `pdfmatrix.py` (the CI-shaped page.pdf + `_Paper` route).

1. Prove it red first (ALWAYS, before reading any result): `cd $B/lanep/dlg2 && xvfb-run -a -s "-screen 0 1500x1000x24"
   python -u run_red.py OUT 0 1400` -> scroll 0: `sheets_no_bottom []`; scroll 1400: `sheets_no_bottom [1..13]`.
2. A battery: `cd TREE && PYTHONPATH=TREE/src:TREE/tests xvfb-run -a -s "-screen 0 1500x1000x24" python -u
   $B/lanep/dlg2/run_ls.py OUT RUNS.json > LOG`; then `python $B/lanep/dlg2/summ.py LOG`. A run is
   `{"id","state","paper","margins","scale"?,"opener"? ("print" | "button:#lsPrint" | "ctrlp"),"scroll"?,"rail"?,
   "viewport"?,"nonchromium"?,"nojs"?,"zoom"?,"select"?,"selection_only"?,"flip"?,"patch"?,"path"?}`. The batteries
   used here are the `$B/scratch/P-A2/n1/*.json` files (copied into the notes' list below if the scratch is gone).
3. A run that says `"flake": "Print preview failed."` is re-run, never read; a driver timeout is re-run ALONE once.
4. The CI route: `cd TREE && PYTHONPATH=TREE/src:TREE/tests python -u $B/lanep/dlg2/pdfmatrix.py OUT deck|guard|ink`.
Limits of the harness, named: select `change` events and checkbox clicks, not pointer clicks on the options; "Save as
PDF" only (no Executive / B5 / Statement / A6 in the dialog: page.pdf covers them); 40 dpi bands (a clip under ~2 pt
is below its resolution — the text-wholly-on-the-sheet check covers the marking's own line).

## 7. WHAT FELL, AND WHAT THE DESIGN DID NOT LIST (for the folder)

Verdicts: **SURVIVED** P1, P3 (schedule deck now measured), P5, P6, P7, P9 (the eleven pins exactly), P10, P14, N1 (no
clip), N3 (no effect), N5 (each behaviour right or a no-op), N6. **MOOT** N2. **UNDECIDED** P11, P12. **Carried, not
re-run** P2, P4, P8, P13. **FELL** (each a correction, none overturns R-100's design):
1. **"The studio scrolls" (the brief's N1 premise) — FALSE for LODESTAR's document** (it cannot scroll; the inner
   scrollers do). `printguard.js`'s scroll block is a no-op here; serving it is still right (the brand rule and the
   selection clear are what LODESTAR needs from it). v3 should SAY this rather than claim the scroll fix for LODESTAR.
2. **v2 §6 witness 4 as worded ("every recovered part equal to today's", Letter / A4 100 %)** — the deck's geometry
   moves by design (bottom strip 549.0 -> 577.5 pt on Letter, -> 561.0 on A4); the words and the sheet counts hold.
   Any existing pin of a deck sheet's 7.3 in geometry would move: none moved in the census (1418 + 1097 green), so
   none exists — the new witness must be the words + K, not the geometry.
3. **A6 200 %: "the bottom strip's second line is cut" (v2 §5) is not what an ordinary deck shows** — the strips wrap
   whole; a one-line marking reader misreads it as UNMARKED. v3's witness reader must join wrapped strip lines.
NEW, not in v2:
4. **N4 — "Selection only" through Ctrl+P prints ONE UNMARKED sheet on T** (blank but for Chrome's header/footer; no
   schedule content can reach it — the slide is unselectable and the rest is hidden in print). LAW 1 class = the launch
   page's unmarked sheet (v2 already owns that class). The prototype's served `printguard.js` closes it (measured).
   v3 needs a witness for it: CI cannot open "Selection only" (ADR-0568: page.pdf has no such option), so the witness
   reads the EVENT (selection empty inside `beforeprint`'s own evaluate, as ADR-0568's does) and the paper only in the
   headed dialog battery. **MEASURED ON `main` TOO** (`ad6bfeb`, `git archive origin/main` into a scratch folder, its
   LODESTAR "2.4.0", the import trap proved): the same selection + Ctrl+P -> `selectionOnly: true` -> 1 sheet, NO marking,
   only Chrome's header/footer ("Timeline — LODESTAR", the loopback URL); and `main`'s `/launch` prints 1 unmarked sheet
   too. A LAW 1-class defect on `main`, content-free (no schedule text can reach the sheet), the same class as the launch
   page's unmarked sheet R-100 (Q5) already put into lane P.
5. **`printguard.js`'s header comment is POLARIS-only** ("Every printed sheet of a POLARIS page carries the session's
   marking because base.css draws it in the @page margin boxes … only Chromium paints margin boxes (from Chromium 131)").
   Shipped inside LODESTAR it misstates why LODESTAR loads it (LODESTAR has no margin boxes; for it the floor is merely
   conservative). Editing it changes a POLARIS asset (the wheel; `tests/web/test_axis_titles.py:84` lists it) — a
   question for the lead, not a builder's choice (section 9).
6. **The `:507` root rule is now a LAW 1 load-bearer for the K = 1 print** (measured: removed, the slide prints three
   times — `T-pos2.log`); its existing twin `test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets`
   (`test_lodestar_studio_browser.py:1080`) holds it. No change; v3 should cite it.
7. **The schedule-deck witness now exists**: the committed twin through the real upload door with the page's own fields
   form (Text9 "IPT/ SUB" + Flag9 "Handoff") gives K = 2 (163 activities), red on T and green on the proto. It needs Java
   (CI has it; `test_lodestar_server.py`'s `_needs_java` / `_needs_large` are the precedent for skipping, and a SKIP of a
   LAW 1 witness is a finding — R-85's rule).
8. **Stale numbers in v2**: the archive is 1,960,368 bytes / 60 members on the proto (v2: 1,853,505); every v2 line
   number that moved is in section 1 (server :201 -> :209, studio :1949 -> :2061, README :105 -> :106).
9. Seen in passing (NOTE, not lane P): with a document scrolled 1400 px, a static page's fixed bottom bar is lost at
   Margins **Default** too (`run_red.py`, headers/footers on: 14 of 14 sheets) — ADR-0568 recorded "Default not
   affected" for `/analysis`; POLARIS's fix scrolls to the top at every margin, so it is covered there. For ADR-0568's
   record only.

## 8. WHAT STAYS UNVERIFIED

A physical printer (P11; Minimum = hardware margins); Chrome / Edge stable, Firefox, Safari (P12; the guard's lift there
is ADR-0566's documentation + the simulation); a pointer click on the dialog's options (select `change` events and
checkbox clicks only); Executive / B5 / Statement / A6 through the dialog (page.pdf only); a Compare DECK (K >= 2) on the
proto; v2's 330-character Compare source at A6 200 %; "Selection only" with scripting OFF
(ADR-0568's limit; no script can clear it); the translate offer (P8, carried); Windows fonts; a real window manager
(Xvfb only).

## 9. FOR THE LEAD AND THE FOLDER (P-F2)

- **ONE LAW 1 finding on `main` (the brief's stop condition), content-free:** `main`'s LODESTAR 2.4.0 prints ONE UNMARKED
  sheet through Ctrl+P + "Selection only" (and, as v2 knew for #738, from `/launch`) — blank but for Chrome's own
  header/footer; nothing of a schedule can reach it (measured: the slide is unselectable, the rest hidden in print). My
  recommendation [default]: NO hotfix on `main` (no content leaves unmarked; the same class R-100 Q5 scoped into lane P);
  lane P's served `printguard.js` closes it on #738 (measured); the operator is told plainly ("don't use Selection only
  when printing LODESTAR"). Nothing makes lane P's approach wrong — the measurements strengthen it (N1: no LODESTAR print
  shape is clipped by a scroll; the served guard also closes N4).
- **Questions for v3's §10** (the folder words them; my default in brackets): (a) does the LODESTAR ADR state that the
  served `printguard.js`'s scroll block is a no-op for LODESTAR (its document cannot scroll) and that its comment speaks
  for POLARIS [YES]; (b) is `printguard.js`'s header comment left untouched (a POLARIS asset; a sentence in LODESTAR's ADR
  instead) [YES — no POLARIS file in lane P]; (c) N4's witness: the event in CI + the paper in the headed battery, as
  ADR-0568 does [YES]; (d) witness 4 restated to "the same words on the same K sheets" [YES]; (e) the witness reader
  joins wrapped strip lines (A6 200 % stays IN the matrix) [YES]; (f) the twin's K = 2 deck (Text9 / Flag9) is a P1
  witness, Java-gated, a skip on CI a finding [YES].
- R-100's answers Q2-Q12 stand on these measurements; none is overturned.
