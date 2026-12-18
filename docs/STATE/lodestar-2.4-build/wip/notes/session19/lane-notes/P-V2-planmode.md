# P-V2 (lane P second verifier, Fable) — state at the moment plan mode came on, and the plan to finish

Plan mode became active at about 17:48Z (2026-12-17), in the middle of STEP 3 of
`/tmp/claude-0/s/288750596897/scratchpad/build/lanes/P-FIX.md`. From that moment I started nothing new,
edited nothing but this file, and only READ logs. This file is the only place I may write, so it also
carries what my notes file could not take.

## Context
- I verify lane P of the LODESTAR 2.5 build (print: every sheet carries the session's marking) on the tree
  `$B/wt/PB` (T = f197e16 + lane P, uncommitted), `$B = /tmp/claude-0/s/288750596897/scratchpad/build`.
- My notes so far: `$B/notes/P-V2.md` (sections 1, 2a, 2b, 3a, 4a + batteries, 5, 6a, 6b — written before plan mode).
- My scratch: `$B/scratch/P-V2` (mutator `mut.py`, job runner `job.sh`, classifier `summ2.py`, probes `probe/`,
  real-dialog driver `dlg/dlgarch.py`, logs `logs/`, `mlogs/`, `dlg/*.log`).
- NOT yet written anywhere but here: the mutant table (3), the pre-fix red run (2c), the gate's test files (6c),
  the comparison with the other agents' notes, and the RETURN file `$B/notes/P-V2-RETURN.md`.

## UPDATE 18:07Z — nothing of mine is running any more
Both background jobs below ended by themselves (the mutant queue at 18:04Z, the gate's test files at 17:54Z).
`ps` shows 0 processes of mine. Step 1 of the plan at the foot of this file is therefore done; steps 2-5 are owed.

## Was running in the background when plan mode came on (started BEFORE it; I did not stop or restart anything)
- `queue.sh jobs1e.txt 3` — my mutant queue (about 29 of 60 jobs left at 17:49Z). Each job copies T into
  `scratch/P-V2/m/`, applies one mutant in the COPY, runs pytest there, writes `mlogs/<mutant>.u.log`, removes the copy.
  It touches my scratch only; T is read, never written.
- `gate_tests.sh` — the gate's test files on T, one file per run, at nice 10; log `logs/gate-tests.log` (last file running).
- NOT started (and not startable in plan mode): `jobs2.txt` (reruns of three jobs that collided, and the
  no-layer witnesses for five redundancy mutants).

## Results in hand (each with its log)
### (1) the diff — PASS
17 files = P-B.patch's 16 + ci.yml's one step (word for word the test job's). Fix loops changed 7 files, all in scope.
No assert deleted or loosened; since P-B's guard module only one docstring line was removed.
### (2) witnesses
- GREEN on T: sheets module `18 passed`, guard module `158 passed` (logs/T-sheets.log, T-guard.log).
- RED on base (T0 copy + the two modules): sheets `11 failed, 7 passed`, guard `158 failed`.
- New witnesses red on my own mutants: W7-Unclassified red by name on vFrameAlwaysCui (deck) and vLaunchAlwaysCui
  (launch); the force witness red on vForceLayer; the child-force witnesses red on each child copy's removal.
- (2c) the descendant witnesses on T with the pre-P-FIX3 stylesheet: QUEUED (last job of jobs1e) — see "remaining".
### (4) the built archive under `python3.10 -I`, the real dialog — PASS
Archive built in a COPY (1,962,306 bytes, 60 members; T's own pyz untouched). Harness proven red (run_red.py: 13 / 14
sheets without the bottom bar when scrolled) and my own driver proven red on the pre-lane-P archive.
48 runs on the build's archive, 0 flakes / timeouts / errors: D1 (10) + D3 (2) K sheets marked; D2 (11) + Unclassified
session rows (5) one marked sheet / K marked sheets; D7 (4) select-all not offered, whole deck marked; D8 scripted rows
(3) marked, scripting-off Ctrl+A (2) the guard sheet, scripting-off PARTIAL rows (3) one blank unmarked sheet = the
disclosed limit, unchanged; hostile-hide rows (8) all marked. R-168's reading re-run on the base archive: marked
sheets, strips + source only.
### (5) moved pins — PASS (13 + the fix loops' text pins and the LAYER anchor; nothing loosened)
### (6) the gate
- statics on T: ruff clean, format 2505, mypy 195 clean, bandit 0, node ok.
- copy's archive: py310 `11 passed`; pyz `36 passed`.
- T's test files, one per run (logs/gate-tests.log): ci wiring 10, action pins 8, browser resolver 5, parity ledger 7,
  audit 3 + 9 xfailed, launch 5, server 197, deck_studio 13, hygiene 13, frame_browser 49, deck_browser 13,
  progress_page 83, studio_browser 80, hygiene_browser 9, POLARIS print guard 122 — all passed.
  Expected reds = REBUILD NEEDED at carry-in: pyz `4 failed, 32 passed` (lockstep), installers `1 failed, 74 passed`
  (`test_embedded_wheel_is_in_lockstep_with_the_source_tree`: the wheel and nine installers must be regenerated).
  Last file (POLARIS every-sheet module) still running at 17:49Z.

### (3) my own mutant hunt — 81 mutants written (mut.py), results so far
Stage 1 runs each mutant against the UNPATCHED witnesses only (mutation twins, anchor checks and the
patched no-layer / layer-alone witnesses deselected), so a red is a behaviour red by name.

KILLED by behaviour, by name:
- sheet rule: min-height for height (s3), 7.3in (s4), 101vh (s6) — W1.
- guard base: guard not hidden on screen (g1) — W1 only (lifted decks gain a sheet); `.ls-guard-empty` not hidden (g2) — W6;
  bars without print-color-adjust (g3) — W6.
- guard mode: all hide copies (g5d), layered hide (g5c — force-show two-ids), id hide (g5b — the no-layer witness, full run),
  layered force (g6f), descendants' visibility (g7), plain child force (g8a), its position (g8c), layered child force (g8e),
  the toggle dropped in each of the three copies (g8f, g8g, g8h).
- python seams: vFrameAlwaysCui (p9a: ONLY the W7-Unclassified deck witness), vLaunchAlwaysCui (p9b), the Unclassified
  twins (p9c: ONLY the scripting-off deck witness; p9d), marking swapped (p12), mMark (p3: only the flip witness),
  bar without its class (p4), without `ls-guard-mark` (p4b), without its inline colours (p5), frame without the guard /
  guard inside `.ls-root` (p7a, p7b), launch the same (p9e, p9f), notice dropped (p10), one bar (p10c).

SURVIVE every unpatched witness — each examined:
- s1 no `box-sizing`, s2 no `overflow:hidden`, s5 `99vh`: 173 passed; the only reds are three "anchor moved" asserts.
  s1: the sheet has no padding or border, so box-sizing changes nothing. s2 / s5: every sheet still marked on the matrix.
- g4a-g4d the notice's colour / ground / colour-adjust / whole style rule: 176 of 176 pass. Cosmetic; the ink is the body's.
- g5 plain hide: equivalent (anything that beats the id-boosted copy beats the plain one; only anchor reds).
- g6a plain force without `display`, g8b plain child force without `display`: the id-boosted and layered copies carry it.
- g6e id force, g8d id child force: survive the unpatched set by design (the layer holds); their witnesses are the
  no-layer ones — NOT RUN yet (jobs2).
- g6b plain force without `visibility`: equivalent — measured directly (probe p3): a rule that hides the guard ELEMENT's
  visibility above the force still prints the marked sheet, because the children are forced visible.

NOT VALID / NOT RUN: g6c vPos and g6d vForcePlain (two of my own jobs collided on one folder; rerun queued in jobs2);
e1-e7, e6a-c, g9, g9b, j1-j2c, p1, p1b, p2, p2b, p10b, p11, p11b, j4, x_preFIX3 — in the running queue.
Dropped by reasoning, not run: p6 (`data-no-i18n`), p8 (guard after the data block), p11c (dict order), j3 (the palette
label: no test names it — grep).

### (3) FINAL — the running queue ended at 18:04Z by itself (nothing was started after plan mode); read from `mlogs/*.u.log`
All my background jobs are finished; T's fingerprint is unchanged (af352fa5… at 17:05Z and at 18:05Z), 17 files,
T's own pyz sha cd95d89d… unchanged.

More KILLED by behaviour, by name (first failing witness):
- lifted, nothing to print: guard force without display (e2a), without position (e2c), descendants' visibility (e3),
  the notice not hidden (e4), children's force gone / without display / without position / on every child (e5a-d),
  the whole block (e7), the sentence dropped from the markup (p10b) — `test_a_descendant_print_rule_cannot_blank_the_nothing_to_print_sheet[…]`.
- conditions: `:not(.ls-paged)` (e6a) and `:not(:has(.ls-print-zone))` (e6b) dropped — red on the five-class descendant shape
  (the rule loses one class of specificity); the lifted condition dropped (e6c) — W6[empty]; guard always on (g9) — W1.
- printguard.js: floor 999 (j1b) — W1; mSel, mSelAsync, the clear moved to `afterprint` (j2, j2b, j2c) — W12 on two pages.
- seams: head order / printguard dropped from the studio head (p1, p1b) — `test_every_asset_the_pages_load_is_served_and_there_is_no_ai`;
  dropped from the launch head (p2b) — the launch asset test and "the page is not in the mode the case names";
  asset type `text/plain` (p11), asset gone (p11b) — the server asset test; the studio sentence (j4) — `NEW_FINE`.
- (2c) T with the stylesheet as it stood before P-FIX3: `49 failed, 58 passed` — exactly the 28 guard-mode + 21
  nothing-to-print descendant witnesses, each "the sheet reads '' / 0 strips". Red before the fix, green on T.

More SURVIVORS, each examined:
- e1 lifted `.ls-root{display:none!important}` dropped: 107 of 107. The frame is already `position:fixed` with every
  descendant `visibility:hidden` in print; the rule is a second belt. Equivalent on every witnessed shape.
- e2b lifted guard force without `visibility`: as g6b — the children's own force shows them.
- j1 floor 0, j1c any brand: survive LODESTAR's two modules (120 of 120). The brand rule's witness is POLARIS's
  `test_only_a_chromium_brand_at_131_or_later_lifts_the_guard` (same file, 122 passed on T). I did NOT run it on my
  mutants: UNVERIFIED by me, carried by v3 section 7.
- p2 launch head order swapped: 287 of 287. `_LAUNCH_ASSETS` is a set, so "printguard FIRST" has no pin on the launch
  page. Behaviour is the same (both scripts are synchronous in the head; the launch script has no print listener).

RED ONLY BY A TIMEOUT:
- g9b the guard block's `@media print` turned into `@media all`: W6[one-cui], W6[one-unclassified] and the flip
  witness fail with "Page.click: Timeout 30000ms" (the app is hidden ON SCREEN in a non-Chromium browser). No witness
  names "the guard is print-only"; POLARIS has `test_the_screen_is_unchanged` and a twin for it. -> TEETH-2.
- g1 (`.ls-print-guard` not hidden on screen): red only through W1 (a lifted deck gains a sheet); no screen witness.

NOT RUN (plan mode stopped `jobs2.txt`): file-level reruns of g6b, g6c (vPos), g6d (vForcePlain) — my first runs
collided on one folder and are void; the no-layer witnesses on g6e (vForceId), g8d, g6a, g8b.
What stands in for them, executed: the module's own twins are green on T (158 passed) — they assert that with the
plain force (or only its position) removed the positioning witness's check returns the blank sheet, and that without
the layer and the id-boosted copy the five-class shape blanks it. So vPos / vForcePlain / vForceId / the id child
copy are red by name through the twins; my independent file-level confirmation of those four is owed.

## Findings so far
- **TEETH-CI (LAW 1, needs the lead's ruling).** Lane P's paper witnesses cannot turn `check` red. ci.yml:
  `check.needs = [test, floor, cui-guard, lodestar-py310, print-marking]`; the two lane P modules run only in `browser`
  (not in needs). In `test` and `floor` (no playwright) they SKIP: measured `4 passed, 172 skipped`. `print-marking`
  names only POLARIS's two modules. This is the hole ADR-0568 / R-104 closed for POLARIS, open for LODESTAR.
  Remedy needs ci.yml + `tests/guards/test_print_marking_ci_wiring.py` (MIN_PASSED 211) + the JDK step for the twin.
- **TEXT-1.** `test_lodestar_print_guard_browser.py`, the POSITIONING comment: "one at or above (0,2,2) that forces
  visibility:hidden on the guard or its children blanks it" — false for the guard element alone (measured held).
- **TEXT-2.** `tests/lodestar/test_lodestar_pyz.py` :488-510, the comment over `MEMBERS`: "NONE of Polaris²'s static
  files any more" and a history that stops at 59 — the tuple under it now holds `printguard.js` (60).
- **NOTE-1.** The guard's "ONE sheet" is two sheets on A6 at 140 %+ (guard mode) / 150 %+ (nothing to print); at A6
  150 % the nothing-to-print sheet's bottom strip is split across the break (sheet 2 reads only "• CUI" / "ASSERTED").
  Content-free; A6 is not a Save-as-PDF paper. The tests print the guard on Letter 100 % only.
- **NOTE-2.** Other properties at (0,0,1) blank the guard (opacity, height 0, transform, margin, font-size 0,
  clip-path, content-visibility, `body{display:none}`). Same exposure as POLARIS; none reachable. The ADR should say
  where R-70's class stops.
- **NOTE-3.** Redundant or cosmetic declarations with no behaviour witness (s1, s2, s5, g4a-d, g5, g6a, g6b, g8b);
  the palette label has no pin.
- **NOTE-4.** `ps.printed()` ends with `emulate_media(media=None)`, which does not leave print media (measured).
- **NOTE-5.** REBUILD NEEDED at carry-in covers the wheel and nine installers too, not only the pyz.
- 0 PRODUCT findings so far.

- **TEETH-2 (not LAW 1; added 18:00Z).** No witness names "the guard block is print-only". `@media print` -> `@media all`
  (g9b) hides the whole app ON SCREEN in a non-Chromium or scripting-off browser and is red only as three 30-second
  click timeouts; the guard shown on screen in Chromium (g1) is red only through a lifted deck's extra sheet. POLARIS
  holds this with `test_the_screen_is_unchanged` and its twin. A screen-only variant of g1 was NOT run (UNVERIFIED).
- **NOTE-6.** The launch head's "printguard FIRST" has no pin (`_LAUNCH_ASSETS` is a set); swapped order passes 287 tests.

## Where I agree and differ with the other agents (their RETURN files read at 18:06Z, AFTER the above was written)
- P-V1 (base 11 failed / 7 passed; the real dialog marked; D7 / D8): the same results here. Its TEETH-1, TEETH-2, CI-1,
  TEXT-1..3 are fixed on T: vForceLayer, vFrameAlwaysCui, vLaunchAlwaysCui red by name in my runs; the ci.yml step is the
  test job's words; the three texts are true.
- P-RV1 NOTE-A (the title box's selection is back after the print): the same here (title [0,12], not offered).
  NOTE-B: re-measured, a named limit, not reachable.
- P-RV2 PRODUCT-1: closed. My run of T with the pre-fix stylesheet gives 49 behavioural reds (28 + 21), P-RV3's 75
  counts the 18 no-layer witnesses and 8 anchor reds as well: consistent.
- P-RV3 TEXT-B (the comment's "(one id)" for the nothing-to-print sheet; six classes are enough) is STILL OPEN on T: the
  comment was not changed after it. I did not re-measure it. My TEXT-1 is another sentence of the same comment.
- P-RV3 NOTE-1 = my NOTE-2 (it also measured `break-before` / `break-after`, which I did not). P-RV3 NOTE-3 = my NOTE-4.
- P-RV3 / P-FIX3 on the lifted condition: "red only through the specificity drop" — my e6a / e6b show the same.
- NEW here, in no other agent's notes (grep of P-V1 / P-RV1-3 / P-FIX1-3 for needs, print-marking, A6 guard, screen,
  the MEMBERS comment: 0 hits): TEETH-CI, TEETH-2, TEXT-1, TEXT-2, NOTE-1, NOTE-6.

## Plan to finish (when plan mode is lifted; all in scratch, nothing in T, no commit, no push)
1. Read the rest of `mlogs/*.u.log` as the running queue ends; classify with `summ2.py u`.
2. Run `queue.sh jobs2.txt 2` (g6b / g6c / g6d reruns; the no-layer witnesses on g5b, g6e, g8d, g6a, g8b).
   Any survivor of the running queue gets one full run of the two modules, failures classified anchor / behaviour.
3. Append to `$B/notes/P-V2.md`: (2c), (3) the full mutant table, (6c), the findings.
4. Only then read `notes/P-V1*.md`, `P-RV1..3*.md`, `P-FIX1..3*.md` and write where I agree and differ.
5. Write `$B/notes/P-V2-RETURN.md` and return the structured answer.
   Verification of the finish: every mutant has a log with a result line; `git -C $B/wt/PB status --porcelain` and the
   T fingerprint (`scratch/P-V2/T.fingerprint`) unchanged.
