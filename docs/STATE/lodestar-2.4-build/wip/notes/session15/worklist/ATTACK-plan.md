# ATTACK-plan — stage E work-list attacked (lens: is the plan checkable and right). 2026-12-10.
Read R-74 first (LEAD-RULINGS-A181.md :4-17); it wins. Tree W = scratchpad/wt-738 (b8ac3528); N = W/docs/STATE/lodestar-2.4-build.
WL = build/STAGE-E-WORKLIST.md, WJ = build/worklist.json. Nothing in the tree was changed; probes were greps and one-line pythons.
Each finding: WRONG / EVIDENCE (quoted) / FIX to the work-list.

## A. Oracles that are wrong or not independent (lens 2)

### P-01 (worst) E-01's oracle counts WORKING days; the rule counts CALENDAR days of the drawn bar
- WRONG: a verifier doing the oracle's arithmetic gets a different k on any bar that spans a weekend/holiday and reports false faults
  (or, worse, "confirms" a wrong rule written the same way).
- EVIDENCE: WL:28-29 "ORACLE: Hand arithmetic ... in whole working days, half-up". Product W/src/schedule_forensics/web/lodestar_schedule.py:802-803
  "ROUNDED TO WHOLE DRAWN DAYS — ``k`` of the bar's ``days`` calendar days (its stored dates, as it is drawn)"; :823
  "days = (finish.date() - start.date()).days  # the drawn bar's length in calendar days". Ruling N/wip/notes/session10/LEAD-RULINGS-A176.md:62
  "snaps to the nearest whole calendar day ON THE DRAWN BAR"; :68 "days = (finish.date() - start.date()).days".
- FIX: E-01 ORACLE := "k = floor((2*num*days + den) / (2*den)) by hand, num/den = Stop-Start / Finish-Start in exact MICROSECONDS (L-15a,
  A176:94-100), days = CALENDAR days between the stored dates; part = k/days to 6 places, None if it rounds to 0; summary/milestone/0% None;
  >=100% -> 1.0 (L-1, A176:10-14); shade_shows in whole days (L-16, A176:101-103)". Witness 24 h UID 389 -> 1.0 (A176:114).

### P-02 E-07's oracle is the product's own function, and the wrong one for LODESTAR
- WRONG: "equal to _cui_marking" uses the rule under test as its own oracle (QC-1 last bullet), and _cui_marking cannot speak for LODESTAR's
  sheets: it reads POLARIS²'s `ai_config.classification`; LODESTAR marks from `lodestar_shell.marking(ls.unclassified)`.
- EVIDENCE: WL:1628-1629 "two strips per sheet equal to _cui_marking for the session (CUI and UNCLASSIFIED, English and Spanish)".
  W/src/schedule_forensics/web/chrome.py:1317 "classified = state.ai_config.classification is Classification.CLASSIFIED".
  W/src/schedule_forensics/web/lodestar_shell.py:69-71 "def marking(unclassified: bool) ... return (\"unclassified\", UNCLASSIFIED_MARKING)
  if unclassified else (\"cui\", CUI_MARKING)". The work-list's own LAW1-164 (WL:1695) "LODESTAR's marking comes from
  lodestar_shell.marking(ls.unclassified), not chrome._cui_marking; tests must use the right source." And R-66 (A179:57-58): POLARIS²'s
  `SessionState` has no `unclassified`.
- Spanish: the i18n catalog holds a KNOWN-wrong translation, so any oracle derived from it would bless the defect:
  W/src/schedule_forensics/web/i18n.py:1007-1008 "\"Controlled Unclassified Information • CUI\": { \"es\": \"Información Clasificada Controlada • CUI\"".
- FIX: oracle = the two sentences TYPED into the check by hand (today's values, htmlkit.py:22-23: "Controlled Unclassified Information • CUI",
  "Unclassified • no CUI controls asserted"), chosen by the classification the PROBE set (POLARIS²: ai_config; LODESTAR: the studio's
  /marking switch), and in a Spanish session the strip must be that ENGLISH sentence unchanged (data-no-i18n, R-52 (1) A178:159; LAW1-200 WL
  names the translated-strip failure). Never read the expectation back from chrome.py / lodestar_shell.py / i18n.py.

### P-03 E-12's seam omits where LODESTAR's slack is computed; its "outside reference" checks only zeros on another file revision
- WRONG (seam): LODESTAR's number comes from `reports/schedule_slack.py::driving_slack`, a standard-library REIMPLEMENTATION, called from
  `web/lodestar_schedule.py`; neither file nor `tests/reports/test_schedule_slack.py` is in E-12's FILES / TESTS.
- EVIDENCE: W/src/schedule_forensics/web/lodestar_schedule.py:87 "from schedule_forensics.reports.schedule_slack import SlackUnavailable,
  driving_slack" and :893 "table = driving_slack(schedule, target)"; W/src/schedule_forensics/reports/schedule_slack.py:9-14 "The number is the
  product's :func:`...engine.driving_slack.compute_driving_slack` ... LODESTAR runs on Python 3.10 with the standard library alone. This module
  repeats the engine's default path ... and ``tests/reports/test_schedule_slack.py`` holds the two together over every tracked fixture".
  E-12 FILES (WL:2883-2886) list lodestar_studio.py, onepager_compare.py, CONTRACT.md, ..., net_guard.py — no schedule_slack.py.
- WRONG (oracle reach): the engine-vs-LODESTAR equality the oracle names is ALREADY an in-suite differential (so re-running it is the build's
  own check), and SSI covers UID 152 with ZEROS only, on an EARLIER revision of the file than the pair.
  EVIDENCE: test_schedule_slack.py:1155-1157 "_targets: Every scheduled task of a file of 80 or fewer; otherwise every k-th to reach about 60,
  and the SSI goldens' own targets"; :1137 the corpus is "every MSPDI fixture" under tests/fixtures (fuse_ltf included). Probe on
  tests/fixtures/golden/ssi_uid152/case.json: 76 values in driving_slack_days_by_uid, 0 of them non-zero. PROVENANCE.json / the MSPDI headers:
  fuse_ltf/Large_Test_File LastSaved 2026-07-15T15:10:00, ssi_uid152/Large_Test_File LastSaved 2026-06-22T12:49:00 (two different saves of
  "00_REFERENCE_INTAKE/mpp/Large Test File.mpp"). WL:3677-3678 "SSI's Directional Path Analysis exports ... cover Large_Test_File UID 152
  (not 5603) - choosing 152 as a second target gives an outside reference."
- FIX: add reports/schedule_slack.py, web/lodestar_schedule.py (_shown, the call), tests/reports/test_schedule_slack.py to E-12. Oracle
  layers, named for what each can refute: (a) the engine on the same bytes (independent CODE, LAW 2's definition — already in-suite for
  sampled targets; stage E adds the exact target and rows the operator saw, see P-05); (b) hand arithmetic for 2-3 links of the trace
  (free time less lag, on the successor's calendar, two decimals half up — schedule_slack.py:19-37 states the rules) — the only check that can
  catch a rule both implementations share; (c) SSI ssi_uid152 = zero-path MEMBERSHIP only, on its own golden file, never on the pair.
  "Right against MS Project" stays UNVERIFIED (the recurring-exception hazard WL:3679-3680 is in both rulers).

### P-04 E-06's oracle counts the wrong population
- WRONG: "a count made by hand from the input rows" — the line counts the WINDOWED document, not the input and not one sheet.
- EVIDENCE: WL:1413-1414 "the line set beside the uploaded file names and a count made by hand from the input rows".
  W/src/schedule_forensics/web/onepager_common.py:95-98 "``doc`` is ... the session's list scoped to its date window ... so the count is that
  DOCUMENT's: the items the window keeps, not the whole list's, and not one slide's". N/wip/notes/session12/STAGE-E-G5.md:14 "N10 ... the count is
  the WINDOWED document's (783 -> 320 rows on the SSI pair, d1.out)" and :17 "N13 ... (\"110 items\" on a sheet that draws 52 ...)".
- FIX: oracle = rows of the input kept by the case's date window (inclusive days, implemented by hand in the probe), "items" for a Timeline,
  "rows" (compared rows) for a Compare (onepager_common.py:111-120 compare_source), the same number on every sheet; date = the probe's clock.

### P-05 E-04 / E-05 count K and swimlanes with the rule under test
- WRONG: E-04 "the product's own value on the same input (LAW 2)" and E-05 "lane / milestone / activity counts by hand from the deck rows":
  K and the lane count ARE the product's rule (deck pagination; deck_lanes). LAW 2's "equals the product's" is about a POLARIS number
  LODESTAR repeats, not about LODESTAR's own pagination.
- EVIDENCE: WL:926-927 "...with an independent parser; the product's own value on the same input (LAW 2)"; WL:1248-1249 "lane / milestone /
  activity counts by hand from the deck rows". W/src/schedule_forensics/reports/onepager.py:3886-3889 "def deck_lanes(deck) ... one per deck
  index, a risk-only swimlane included — what the subtitle and the headline count".
- FIX: K = slides in the exported PPTX (zipfile, ppt/slides/*.xml) == pager pages in the DOM == printed sheets (Letter, A4); lanes = distinct
  swimlane NAMES across all K slides read from the PPTX ("Lane name: " shapes, R-65 A179:47-48) — say explicitly whether a risk-only lane counts
  (deck_lanes' docstring says yes: that is a definition to check, not to copy); milestones/activities from the case's INPUT after the window.

### P-06 E-03 / E-04's "released 2.4.0 output (exports_2_4_0 / H)" names no artifact, and the K = 1 promise has ruled exceptions
- WRONG 1: "exports_2_4_0" exists nowhere as an output; the nearest thing is a TEST CONSTANT of the build (testimony), and the 2.4.0 program must
  be pulled from git history on a SHALLOW clone.
  EVIDENCE: grep of N for "exports_2_4_0": 0 hits. W/tests/reports/test_record_2_2.py:490 "EXPORTS_2_4_0 = {" ; :26 "git show
  bb33bd23:lodestar/LODESTAR.pyz    # LODESTAR 2.4.0"; N/wip/notes/session14/NEXT-LEAD-PROMPT.md:57 "The clone is SHALLOW".
- WRONG 2: byte-equality at K = 1 is NOT the rule for every case: A177:198-199 R-25 (2) "\"K = 1 is HEAD's bytes\" EXCEPT the five
  AT_THE_FLOOR cases"; A178:20-22 R-28 "K = 1 STATE: H's bytes plus the three `null` keys, EXCEPT the five AT_THE_FLOOR cases, compare-030's notes
  and the words R-31 moves"; A176:30-36 L-1.3/.4 (complete tasks now write "Done part" 1.0 — Z digests moved); A177:173-174 R-21 "no released
  program reads a schedule".
- FIX: oracle = run `git show bb33bd23:lodestar/LODESTAR.pyz` (after `git fetch --depth=1 origin bb33bd23`) under Python 3.10 -I on the Excel-list
  cases and compare bytes; carry the exception list above BY NAME (five AT_THE_FLOOR, compare-030, R-31 words, three null keys); schedule decks
  have no 2.4.0 oracle (refused as format 4, NUM-306) — say so.

### P-07 E-10's "restored by the released 2.4.0 reader" cannot hold for a schedule record
- EVIDENCE: WL:2590 "A record written by the build and restored by the released 2.4.0 reader and by the build"; A177:173 "no released program reads
  a schedule (P5 \"format 4\", `lodestar_schedule` 0 in every released pyz)"; WJ NUM-306 "released 2.2.2/2.4.0 restore 130 items; a schedule deck
  is refused ('format 4')".
- FIX: split the oracle: Excel-list records -> 2.4.0 (bb33bd23) restore, cells equal; schedule (format 4) records -> 2.4.0 REFUSES by name, the
  build restores; an eleven-cell 2.4.0 record restores with no done part (A176:33).

### P-08 E-02's oracle reads POLARIS²'s token file only
- EVIDENCE: WL:339-340 "Contrast computed by an independent WCAG formula from the theme tokens in sf-themes.css ... (all four views)". LODESTAR's
  tokens are W/src/schedule_forensics/web/static/lodestar_tokens.css with `[data-theme="dark"]` :194, `"bright"` :203, `"contrast"` :288,
  `"console"` :363; the D2t ties in E-02 name LODESTAR and POLARIS² palettes together: WJ NUM-215 "dark-1 B=223, bright-3 B=249, print-3 B=249,
  apollo-7 G=171".
- FIX: oracle reads BOTH token files (sf-themes.css four views for POLARIS²; lodestar_tokens.css dark/bright/contrast/console + the print
  palette for LODESTAR), half-up done tones computed by hand, contrast by an own WCAG formula; R-68's paper legibility (print-color-adjust,
  ink on ground >= 4.5:1, A179:84-89) belongs here or in E-07, not both.

### P-09 E-08's "byte search of ... PDF text" cannot see compressed streams
- EVIDENCE: WL:2030-2031 "a byte search of every sink (DOM, PDF text, PPTX/XLSX members, record, logs)"; N/.../STAGE-E-G5.md:23 "L5 ... T9 DOM only
  (ATK2-Pj: page.pdf bytes cannot be searched) -> PDF half UNV". pdftotext is present here (/usr/bin/pdftotext).
- FIX: PDF = pdftotext per page (and the embedded record attachment extracted), PPTX/XLSX = every zip member decompressed; logs = the server's
  stdout/stderr of the probe run.

## B. Lines built at an old head and changed by a later ruling (lens 3) — a verifier would check the old wording

### P-10 L-15 superseded every witness value; four lines still carry them OPEN in E-01 / E-03 / E-14
- EVIDENCE: A176:78-80 "Every witness value in the brief (0.002597, 0.737582, 0.712773, 0.275048, 0.276462, 0.75, 0.091498) is SUPERSEDED";
  A176:114 "24 h UID 389 (67 %) is shaded whole". Still open: WJ NUM-138 (E-01, PLAN-R.md:26) "UID 4593 1.0 % -> 0.002597, UID 6997 51.0 % ->
  0.737582"; NUM-139 (E-03, PLAN-R.md:28) "frac min 0.002597 max 0.996289"; NUM-176 (E-03, PLAN-R.md:187) "witnesses 0.002597 / 0.737582 /
  0.276462, the 24 h file's 0.0 / 1.0 / 1.0 / 0.75, Large Test File 2's 0.091498"; NUM-140 (E-14, PLAN-R.md:30) "UID 389 -> 0.75".
  The synthesizer DID supersede NUM-251 on the same passage (WJ closed: "superseded by .../LEAD-RULINGS-A176.md:78") — inconsistent.
- FIX: mark NUM-138, -139, -140, -176 superseded-by A176:78 (and :114 for 389); the verifier recomputes every witness by P-01's arithmetic.

### P-11 L-1 reversed the summary/percent rule; NUM-144 still states the old one
- EVIDENCE: WJ NUM-144 (E-01, PLAN-R.md:42) "the layout shades >= 100 % from the PERCENT for every item". A176:6 "L-1 — REVERSED. No SUMMARY is ever
  shaded, at any percent"; product onepager.py:3298-3312 shade_part(schedule=True) "return done_part".
- FIX: superseded-by A176:6-29; the line to check is NUM-246 / NUM-248 (already open in E-01).

### P-12 The source line's carrier changed twice; LAW1-172 checks the dropped chip
- EVIDENCE: WJ LAW1-172 (E-06, ATK-Pj-RETURN.md:21) "R-39: the chip carries a sheet line 'SOURCE: list-005.xlsx · DATA DATE ...'". Superseded by
  A178:124-125 R-44 "Q-Pj1 DEFAULT REVERSED: the source line is the EXPORT's string (Ps), not the `.prov-chip`" and R-42 (A178:103-113: it
  carries the CLOCK's date, "generated …").
- FIX: superseded-by A178:125; the line to check is "Source: <file> · N items · generated <clock date> by <program>" (onepager_common.py:105-108).
  Same class: NUM-159 (E-03, PLAN-R.md:92) "the n-slides sentence as a deck note" — R-33's interim note (A178:54-57) was REMOVED by Pj (R-45
  A178:132 "Pj REMOVES `#opDeckNote` / `#opcDeckNote` when it builds the pager"): mark it superseded.

### P-13 The deck-time lines measured an instrument R-20 replaced
- EVIDENCE: A177:159-166 R-20 "R-9's premise 'the test's clock measures the product' FELL ... each times the deck in a CHILD interpreter that is
  PROVEN untraced ... COLD each run, min of 3". Still open: WJ NUM-285 (E-14) "the 3 s bound passes only warm (depends on the _em cache)";
  conflict X-04 (WL:7700-7705) compares pre-R-20 in-process timings (Pa-v1-r1, Pa-v1-r2, JOIN-v) with post-R-20 ones (JOIN-v-r1).
- FIX: NUM-285 superseded-by A177:163-166; X-04 is not a conflict (two instruments) — drop it; the check re-measures with R-20's child method.

### P-14 Ruling 16 lines sit inside check areas (R-74: areas hold only what IS built)
- EVIDENCE: R-74 (LEAD-RULINGS-A181.md:12-13) "stage E's CHECK AREAS hold only lines of what IS built at the head. No agent builds any part of
  ruling 16". In areas today: NUM-102 (E-09, NEXT-SESSION.md:57), NUM-051 (E-11, STAGE-C-PLAN.md:30 "C3 adds ONE archive member
  (reports/schedule_variance.py)"), NUM-100 (E-11, "stage C but ruling 16"), NUM-079 (E-12, NEXT-SESSION.md:238), NUM-099 (E-12,
  S7-lead.md:133), NUM-114 (E-15, REST-OF-C-PLAN.md:174 "C3, C4, C7, C8, C9 are numbers").
- FIX: move all six to the R16 list "awaits the operator"; close X-01 by R-74 (WL:7682-7688).

## C. Seams, pointers and the plan's own labels (lens 1)

### P-15 The FILES lists are polluted by a substring matcher and cut at twelve
- EVIDENCE: build/scratch/synth/pointers.py:77-79 "t=find_text(s2.split('.')[-1]) ... return ('found',t+' (last component)')" — find_text returns the
  FIRST file containing the substring, so WL:35-38 "l15_after.out -> src/schedule_forensics/desktop_icon.py:10 (last component)". desktop_icon.py
  (the desktop-shortcut icon module, ADR-0540, its line 1) is in the FILES of 12 of 15 areas (61 pointer hits). WL:1700
  "lodestar_shell.marking -> tests/reports/test_onepager_deck_render.py:361" (the definition is lodestar_shell.py:69). WL:39 "_done_part ->
  lodestar_schedule.py:221" (the def is :794). build/scratch/synth/write.py:63 "f.most_common(12)" caps FILES/TESTS at 12 although the areas'
  resolved src files number 11-36 (E-07: 36, E-08: 28).
- FIX: drop every "(last component)" hit; resolve a name by `def name` / `class name` / `name =` in src, else "NOT FOUND"; list every file, not
  the top twelve; remove desktop_icon.py, ai/factory.py, ai/ollama_process.py, launcher.py wherever only a spurious hit put them.

### P-16 "plan" vs "build" mislabels the BUILT stage C, and the label is lost in the JSON
- WRONG: WL:22-25 tags a line "plan" when its srcs are CONTRACT / NEXT-SESSION / sessions 5-9 ("the line as planned, which the build may have
  changed"); but session 8's wave 2 BUILT the rest of stage C, and NEXT-SESSION.md:57 sends its Law 1 and numbers to stage E.
- EVIDENCE: N/wip/notes/session8/S8-lead.md:379 "**STAGE C IS BUILT BUT FOR RULING 16.**"; N/NEXT-SESSION.md:56-57 "ruling 16 (numbers) is not
  built; Law 1 and the numbers get their Fable attack in stage E." E-09 is 54 of 60 "plan" lines, E-12 32 of 39 (counted from WJ srcs).
  WJ entries carry no tier key at all (keys: id, cat, claim, srcs, status, status_note, pointers_*, area, raw).
- FIX: tag "stage-C built (session 7-8)" apart from "plan only"; write the tier into WJ; for a stage-C line the verifier locates the code by
  behaviour, it does not skip it. Scope question below (lead_ruling_needed).

### P-17 Misfiled lines
- EVIDENCE: NUM-535 and LAW1-323 (the guard merged in 811be591: H_CENSUS 627->629, the force-rule test) sit in E-04 (deck K), not E-07 (the guard);
  LAW1-292 (E-14 "reading files") is Pe's marking recheck ("recheck LAW 1 for A2 (both sessions), the A2 twin, B1, C1 plus twin and C3").
- FIX: move NUM-535, LAW1-323 to E-07 (or the new guard area, P-20); LAW1-292 to E-07.

## D. Size (lens 4)

### P-18 Eleven of fifteen areas exceed ~40 lines; most exceed ~6 source files
- EVIDENCE (counts from WJ): E-01 72, E-03 89, E-04 81, E-05 41, E-06 52, E-07 89, E-08 76, E-09 60, E-14 50 lines; E-02 39 and E-12 39 sit at
  the cap; resolved src files per area 11-36. WL:22 concedes "The ~40-lines cap cannot hold".
- FIX (splits by seam, after P-10..P-14 and P-17 remove stale lines):
  E-01a `_done_part` + witnesses (lodestar_schedule.py) | E-01b shade_part / shade_shows / legend across painters (onepager.py, lodestar_slide.js,
  pptx.py, pdf.py) — the record's "Done part" cell goes to E-10.
  E-03a the cut and capacity (onepager.py deck/pager, floors, ladder, deck_gutter R-17) | E-03b censuses and population counts (tests/reports
  deck_population.py, deck_oracle.py) — and drop the 38 plan-only lines a build line restates.
  E-04a exports' K (Pa/Px: pptx.py, pdf.py, onepager_actions.py) | E-04b state/pages data and K = 1 equality (Pb/Pq: lodestar_studio.py,
  server.py, /api/state, R-28) | Pe's lines -> E-07.
  E-07a POLARIS² printed sheets: base.css margin boxes (#756), printguard.js + chrome.py guard (#757, R-70/71), Pj sheets (onepager.js,
  app.css) | E-07b LODESTAR printed / exported strips (lodestar_studio.js/.css, lodestar_shell.marking, pptx/pdf strips, Pe A2/B1/C1, K1Z) |
  E-07c translation (data-no-i18n on strips, source line, pager; i18n.py:1008).
  E-08a screen/print DOM sinks | E-08b export, record and log sinks.
  E-09a server doors and routes (lodestar/server.py, intake.py, R-L1) | E-09b disk, temp folders, the Java bridge (mpp_bridge.py).
  E-06a POLARIS² data-source (onepager_common.py, onepager.py/onepager_compare.py) | E-06b the studio's state `source`, _preview, print.
  E-14a importer parity / goldens | E-14b timings and weights (R-20, R-28, R-40).

## E. What stage E owes that no area holds (lens 5)

### P-19 The shipped artifact on its 3.10 floor is checked nowhere
- EVIDENCE: the archive computes the numbers on Python 3.10: schedule_slack.py:11-12 "LODESTAR runs on Python 3.10 with the standard library
  alone". No area ORACLE names 3.10 (WL:28-3340: only E-09 runs "the built archive (LODESTAR.pyz) ... as its own process", no version); the
  3.10 items are only in STAGEF/UNVER/BACKLOG/ATTACK (WJ grep "3.10|py310": 0 area entries). Python 3.10 exists here (/root/.local/bin/python3.10).
- FIX: a precondition line for every LODESTAR area: `python tools/lodestar/build_lodestar.py --check` (pyz == src), then E-01's witnesses,
  E-12's real-pair values and one export per program are produced by `LODESTAR.pyz` under python3.10 -I and compared with the src run.

### P-20 The print guard merged into the build has its own LAW 1 lines that no area names
- EVIDENCE: N/wip/notes/session14/NEXT-LEAD-PROMPT.md:3 "stage E is the one check of every NUMBERS and LAW 1 line (G1-G6, and now the print
  guard merged into the build)"; :14-17 "the deck under main's guard — a browser not shown to be Chromium prints K = 1, 2, 3 (Letter, A4) as ONE
  sheet with both bars and the notice ... its twin (force rules removed: the two bar faults by name); the no-layer case". WL grep "K = 1, 2, 3": 0.
  R-71 (A180:25-28): the converse closed; "OUT of the class, disclosed, not fixed: ... `visibility` / `opacity` / an inline `!important` style /
  an earlier-declared page `@layer`"; "the hide rule's real specificity is 0,3,2". Only Chromium is installed here (/opt/pw-browsers:
  chromium-1243 and headless shells; no firefox, no webkit), so "a real Firefox / Safari print" (WL:1630) cannot run in this container.
- FIX: an explicit guard area (E-07a above): under the not-Chromium simulation, every POLARIS page and the #738 deck at K = 1, 2, 3 on Letter and
  A4 print ONE sheet carrying both bars + the notice, with the deck's own print rule active; with the simulation off, Chromium prints K marked
  sheets; the specificity 0,3,2 recomputed by hand from base.css; a census that no src stylesheet uses the four disclosed-out mechanisms.
  The real-browser print stays UNVERIFIED (say so); LODESTAR's own pages carry no guard (LAW1-319) — that is operator question Q11, not a check.

### P-21 Installers / wheel hashes in E-11 are stage F's, and the "A0923 items" are unenumerated
- EVIDENCE: WL:2744-2745 E-11 oracle "the wheel / installers rebuilt and hashed"; session14/NEXT-LEAD-PROMPT.md:68-69 "stage F (the version bump:
  LODESTAR 2.5.0, the installers ...)" — hashes taken at E are invalidated by F's bump. WL:3793 / :3815 / :3858 "the A0923 items carried by earlier
  rulings" — no item named, so no verifier can check or close it.
- FIX: E-11 keeps only "the exports the build writes today" (slides/pages == K, members, annex, strips, source line); installers move to STAGEF.
  The lead enumerates the A0923 items (their ids) or drops the phrase.

## F. Ruling 16, ZF-09, the slack numbers on the real pair (lens 6)

### P-22 Ruling 16: nothing to compute; the operator decides first — and the work-list's question is not R-74's question
- EVIDENCE: R-74 (A181.md:14-15) "The operator is asked ONE question (build it in 2.5.0, or 2.5.0 ships without it) together with O3 and O5".
  WJ record_questions Q13 asks instead "Do you still want to come back to the Finish Variance ... later, rather than in 2.5.0?" and no question
  carries O3 or O5. O3 / O5 text: N/wip/notes/session7/plan/STAGE-C-PLAN.md:438-439 "O3 — on the Compare page, what should the new figure show?
  (a) One column for last month's file and one for this month's. (b) Those two and the change between them. (c) This month's only." and :444-445
  "O5 — a task with no baseline date: (a) show a dash. (b) show 0 ...".
- WHAT A CHECK WOULD COMPUTE, only if the operator says "build it": Finish minus the chosen date field in working days (two decimals half up),
  against MS Project's Finish Variance on the operator's machine (O2) — the corpus's stored FinishVariance is MPXJ's, not MS Project's
  (WJ closed NUM-065: "Every stored FinishVariance in the corpus is MPXJ's own calculation, not MS Project's"), so no in-repo oracle exists.
- FIX: replace Q13 by R-74's question; add O3 and O5 verbatim in plain words; default "not in 2.5.0; stage F's ADR and README say so".

### P-23 ZF-09: computable now, no operator needed; two of its "conflicts" are already settled by later-wins
- WHAT A CHECK COMPUTES, per Timeline deck of the population and the real pair: headline "<L> swimlanes, <M> milestones and <A> activities on
  <K> slides" (web/onepager.py:754-777 slide_sentences) where K == slides in the PPTX == pager pages == printed sheets; L == distinct swimlane
  names over all slides (P-05; risk-only lane per deck_lanes' stated definition); M + A == the windowed document's items, M == milestones
  (a risk is not a milestone, WJ NUM-182 d.16). Compare: NO slide count in its headline (R-27, A178:8-9) — the pager-equals-headline line is
  Timeline-only (R-49 F3, A178:146). Records to settle with numbers: t3-ssi-timeline-window "816 swimlanes, 86 milestones and 783 activities on 29
  slides" vs H's 39 drawn (A178:9-10); timeline-006 38 lanes on 2 slides vs H 35 (WJ ZF09-021).
- EVIDENCE that X-02 / X-03 are not open conflicts: the brief's rule is "later wins"; R-27 (A178:6-8, session 12) "BUILT now (Timeline headline,
  the studio's HUD SWIMLANES, POLARIS²'s Timeline headline)" post-dates P-PLAN.md:225; R-49 F3 (A178:146-147) "pager K == headline K for the
  Timeline only" post-dates R-47 (:139) and Pj-RETURN.md:24.
- Also owed and in no area: "1 swimlanes" (WJ ZF09-022 "a pre-existing plural defect"): the code still writes f"{drawn} swimlanes"
  (web/onepager.py:777, in slide_sentences' `head`). It is a words line for the operator / stage F, not a number.
- FIX: put ZF09-037 / the N2 line as an open NUMBERS line in E-05 (today N2 = NUM-476 sits in the CLOSED appendix as "superseded by
  STAGE-E-G5.md:45", whose words are only "N2 -> F3", a re-mapping, not a check); close X-02, X-03 by later-wins; X-08 ("K3 plus annex 4" vs
  "K3 with 1 annex page") reads as one fact (the annex is page 4) — a recount, not a conflict.

### P-24 The slack numbers on the real pair: computable now, but "right" only means "equals the engine"
- WHAT A CHECK COMPUTES: on tests/fixtures/golden/fuse_ltf/Large_Test_File{,2}.mspdi.xml.gz (PROVENANCE.json: sources "00_REFERENCE_INTAKE/mpp/
  Large Test File.mpp" / "Large Test File2.mpp"; UID 5603 is present in both — probe), target UID 5603: (1) engine
  compute_driving_slack per task, per file; (2) LODESTAR's schedule_slack.driving_slack on the same bytes, and the archive's /api/target answer
  under Python 3.10 (P-19); (3) the change = current - prior per row, signed, two decimals half up; (4) hand arithmetic for 2-3 links of the
  trace (P-03 b). Compare with the 15 rows S8 saw: N/wip/notes/session8/S8-lead.md:371-375 "Unique ID 5603 — shows **15 rows with values** ...
  (`+0.00` … `+661.11`; e.g. prior 56.00, current 686.36, change +630.36)", selection "the 9th flag and the 26th swimlane field" (:371).
- CAVEATS the check must state: the S8 probe took .mpp paths as arguments (lead-probe-g5-slack.py.txt:3 "<prior.mpp> <current.mpp>") so which
  copy it read is UNVERIFIED and it went through the archive's MPXJ bridge, not the committed MSPDI — the check either converts the intake .mpp
  (java is present: /usr/bin/java) and diffs with the golden, or says the 15 numbers are re-derived on the golden only. "Right against MS
  Project / SSI" for 5603 is UNVERIFIED (no SSI export for 5603; P-03) — an operator ask (an SSI run for 5603 on these two files), not a
  stage E check.

## G. Scope

### P-25 (lead ruling) Is stage C's built LAW 1 / NUMBERS work in stage E?
- EVIDENCE: R-48 (A178:143) "stage E (Fable: every NUMBERS / LAW 1 line G1-G6)"; NEXT-SESSION.md:56-57 (session 8, about stage C built on Opus)
  "Law 1 and the numbers get their Fable attack in stage E". E-09 and E-12 are mostly such stage C lines (P-16).
- FIX: the lead rules whether E-09 / E-12's stage-C lines (sessions 7-8, wave 2) are checked in stage E or recorded as "stage C, Opus-verified,
  no Fable check" in stage F's ADR. Until ruled, they are not "plan" lines to skip.
