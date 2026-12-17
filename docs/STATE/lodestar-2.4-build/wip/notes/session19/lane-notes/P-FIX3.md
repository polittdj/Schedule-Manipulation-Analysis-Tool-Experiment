# P-FIX3 notes (lane P loop 3 fixer, Opus 5.5 high, session 19). Scratch: scratch/P-FIX3/. T = wt/PB (edits: lodestar_studio.css guard block + the guard test module ONLY).
## start
- Read: P-FIX.md whole (incl. LOOP 2/3), LEAD-RULINGS-A185 (R-175..R-182), P-RV2.md + RETURN, P-FIX2-RETURN, the guard CSS block (:531-565), the guard test module whole (599 lines), print_guard() markup.
- Markup: div.ls-print-guard > [div.ls-mark-bar.ls-guard-mark, p.ls-guard-notice, p.ls-guard-empty, div.ls-mark-bar.ls-guard-mark].
  .ls-mark-bar has no display (a div: block) -> forcing display:block keeps its normal box. p: block.
- Toggle as T has it: guard mode (html:not(.sf-print-marks)) -> notice shown, .ls-guard-empty hidden by the base (0,2,0) display:none on EVERY page
  (W6 expects NOTICE on empty + launch too). Lifted + nothing to print (W8) -> notice display:none, empty display:block (both NOT !important).
## 15:11Z — RED on T measured (scratch/P-FIX3/probe3.py on c/ref0 = copy of T; logs/ref0-probe3.out), import line = c/ref0
- GUARD mode (NOT_CHROMIUM), deck/one/launch/empty x layer/no-layer: EVERY descendant shape -> ["the sheet reads ''","0 strips read the marking, not 2"]:
  body *{display:none} (0,0,1); body.sf-hostile :not(keep) (0,2,1); classes (0,5,1); two ids (2,3,1); body * absolute / fixed -300in. PRODUCT-1 confirmed, wider than P-RV2's 2 shapes.
- LIFTED W8 (Chromium, nothing to print) launch/empty/compare-empty: body * display / absolute / fixed -> BLANK; ALSO body>*{position:absolute;top:-300in} (0,0,1) -> BLANK
  (the lifted element has NO position force: TEETH-A's class on the lifted path, never witnessed). body>*{display:none} -> OK (element force 0,5,2).
- body *{display:block!important} (a descendant FORCE-SHOW): guard mode shows .ls-guard-empty under the notice (sheet = marking NOTICE NOTHING marking: still marked);
  lifted empty/compare-empty print 2 sheets (scripts etc. shown). NOTE only: not the brief's shapes, not unmarked-guard; recorded for the lead.
## PLAN (QC-3) — assumptions to attack before the CSS edit
 A1 the children are the gap: forcing display+position on .ls-mark-bar + .ls-guard-notice (guard mode) holds every shape the element holds. -> test via the fix + witnesses.
 A2 .ls-mark-bar/.p have display:block normally (.ls-mark-bar sets no display: css :114) -> forcing display:block changes no normal render. -> W1-W12 + sheets module green.
 A3 the .ls-guard-empty toggle: guard mode = NEVER shown (W6 expects NOTICE on empty + launch); lifted + nothing to print = shown. Child force in guard mode
    excludes it (>:not(.ls-guard-empty)); lifted force = >:not(.ls-guard-notice) under the SAME body condition.
 A4 mirror the element's copies: plain carries display+position, id-boosted + layer display only -> each copy has its own teeth (else plain is equivalent).
 A5 the "empty-page case where .ls-guard-empty must show" = the LIFTED W8 sheet (the only place it shows) -> the lifted rules change too (children display+position
    AND the lifted ELEMENT's position: body * position also matches the element). Same file, same block. LEAD NOTE (not STOP): it also closes body>* position on W8.
 A6 existing anchors: LAYER (the whole @layer block) MUST change (a no-@layer browser drops the whole block, children's copy included) -> pin moved BY NAME;
    mut.py's anchors (vPos ";\n    position:static!important}" count 1, mEmpty prefix count 5, mHide 3, mVis 1) kept by formatting (one-line child rules; the
    lifted .ls-guard-empty line REPLACED, not added).
## 15:17Z — witnesses written in T's guard module (tests only so far), RED on the pre-fix CSS (copy c/w = T + new module, LAYER reverted in the COPY
 only so NO_LAYER still applies to the old CSS). logs/w-red.log, import = c/w: 75 failed:
 BEHAVIOURAL "the sheet reads ''" (one blank unmarked sheet): cannot_hide_or_move_the_guards_bars_and_notice 28/28; without_the_layer_the_guards_children_still_hold 18/18;
 cannot_blank_the_nothing_to_print_sheet 21/21. Twins 7 + anchors-once 1: anchor absent (the CSS they mutate does not exist yet) — expected.
 Also in the module (text, QC-2: made false by the fix): docstring bullet + POSITIONING comment (TEXT-1, limits to be MEASURED) + the force-twin docstring:
 "the stylesheet's only position:static" -> "the guard ELEMENT's only" (P-FIX2's twin docstring otherwise kept). LAYER pin MOVED by name (old in a comment).
## 15:18Z — the CSS (T: lodestar_studio.css guard block ONLY), then GREEN
 guard mode: + plain  `html:not(.sf-print-marks) body>.ls-print-guard>:not(.ls-guard-empty){display:block!important;position:static!important}` (0,3,2)
             + id     `html:not(.sf-print-marks):not(#ls-print-guard) body>.ls-print-guard>:not(.ls-guard-empty){display:block!important}` (1,3,2)
             + layer  `    html:not(.sf-print-marks) body>.ls-print-guard>:not(.ls-guard-empty){display:block!important}` (inside the existing @layer block)
 lifted (W8): element rule + `;position:static!important`; `...>.ls-print-guard .ls-guard-empty{display:block}` REPLACED by
             `...>.ls-print-guard>:not(.ls-guard-notice){display:block!important;position:static!important}` (0,6,2), the same body condition.
 + the block comment (children force; plain copies carry position; lifted = ONE unlayered copy). No colour, no token change.
 c/fix (copy of T): guard module 158 passed (83 old + 75 new) [logs/fix-g.log]; sheets module 18 passed [fix-s.log] (W1-W5 unchanged);
 page_hygiene 13 passed (the colour census); launch 5 passed.
 Archives built in COPIES: c/pyzfix "wrote lodestar/LODESTAR.pyz (1,962,306 bytes, 60 members)", member css == src (sha e8da3513…);
 c/pyzref (pre-fix T) "(1,961,530 bytes, 60 members)", css sha 40c53b94 == T's pre-fix css.
## 15:38Z — TEXT-1 (the POSITIONING comment's limits) MEASURED on c/fix (probe_lim.py, logs/fix-lim.out, import = c/fix): 14 rows, MISSES 0
 HELD: guard pos (0,2,1) body-class; guard vis desc (0,2,1) and (0,0,1); lifted desc display classes (0,5,1).
 BLANK (the named limits, as the comment states them): guard pos (0,2,2) TIE `html:not(.sf-a) body.sf-hostile>*` (deck + launch) — the later page rule wins a tie;
 guard pos one id `:root:not(#sf-a) body>*`; guard pos desc (0,3,1) `:root:not(.sf-a):not(.sf-b) body *` (it matches the guard element too: the element's (0,2,2) binds);
 guard vis (0,2,2) TIE and one id (NOTE-B, children included); lifted desc display one id, lifted pos one id, lifted element display two ids.
 NOTE (not built, not the brief's shapes): `body *{display:block!important}` (a descendant FORCE-SHOW) in guard mode prints the notice AND "Nothing on this page
 prints…" between the two bars (still marked twice) — on T before the fix too (probe3 desc-show). On a LIFTED empty page it printed 2 sheets on T (probe3) — the
 page's script/data elements shown; the lifted path has no hide rule for body children. Lead's call whether that class (R-71 on the lifted path) is wanted.
 force-show on a LIFTED deck (probe_show.py, c/fix): k3 prints 14 sheets = 11 BLANK (no text at all: LODESTAR's own body.ls-app *{visibility:hidden}) + the 3
 marked slides; example 2 sheets both marked twice. No unmarked TEXT. NOTE only.
## 15:55Z — archive + other readers
 c/pyzfix: test_lodestar_pyz 36 passed; test_lodestar_py310 (LODESTAR_PYTHON310 = uv's 3.10.20) 11 passed. On c/fix (archive NOT rebuilt): pyz 4 failed / 32 passed =
 the 4 lockstep reds (byte_identical, members_allowlist, exactly_60_members, static_members == served) = REBUILD NEEDED at carry-in (the CSS ships in the archive).
 c/fix: progress_page 83, server 197, schedule_controls 51, summary_fit 5, airgap 5 passed. audit_20260923_doc/tst + intake_manifest FAIL on the copy (it has no
 docs/ CLAUDE.md .git): environment of the copy, run on T itself at the end.
 Gate on T: ruff check . "All checks passed!"; ruff format --check . "2505 files already formatted"; mypy src/ "Success: no issues found in 195 source files";
 bandit -q -r src exit 0; git status 17 entries (unchanged).
## mutants (copies of T, my mut3.py for the new forces; P-RV1's mut.py for the rest, incl. vForcePlain/vPos — P-RV2's mut2.py post-asserts that NO
 position:static!important is left, false after P-FIX3 by design, so it refuses; mut.py's anchors are exact and still count 1). summ.py = behavioural vs anchor-moved.
 vLiftCond (the lifted child rule's body condition dropped): RED BY NAME 3 (cannot_blank_the_nothing_to_print_sheet[{launch,empty,compare-empty}-classes-out-rank-the-child-force]):
   the condition is also the rule's specificity (0,6,2 -> 0,4,2). Its "shows on a deck page" half is EQUIVALENT for the child rule alone: on a lifted deck the guard
   ELEMENT is display:none (base rule + the element's own condition) so no child can show; sheets module 18/18 green under it. Added vLiftCondAll (the condition
   dropped from EVERY lifted rule -> the guard on every lifted page) to show the deck-page half.
## 16:04Z — ALL MUTANTS (33), copies of T, every log's import line = its own copy; summ.py (behavioural = not "anchor moved"; the anchors-once tests listed apart)
 NEW (guard module, 158 tests unless "both" = guard + sheets 176):
  vChildPlain 25F: beh 21 = descendants-{absolute,fixed,body-class-absolute} x {deck,one,launch,empty} (12) + no-layer x {deck,one,launch} (9).
  vChildPos (only the child position:static) 25F: the SAME 21.   vChildId 5F: beh 3 = without_the_layer_the_guards_children_still_hold[{deck,one,launch}-classes-out-rank-the-child-force].
  vChildLayer 35F: beh 4 = cannot_hide_or_move_the_guards_bars_and_notice[{deck,one,launch,empty}-descendants-out-rank-the-guard] (+30 anchor-moved: LAYER).
  vToggle (plain copy's :not(.ls-guard-empty) -> *) 90F beh 86 incl. W6 x10, W7 x4, flip, R-70 x12...; vToggleId 74F beh 72; vToggleLayer 91F beh 60 (+30 anchor).
     -> the sentence shows on a GUARDED DECK (W6[deck-*] red by name: sheet reads marking NOTICE NOTHING marking) for each copy's condition.
  vLiftChild (both; the lifted child rule put back as before) 20F: beh 18 = cannot_blank_the_nothing_to_print_sheet[*] all 18 descendant rows.
  vLiftChildDrop (both) 33F: beh 31 = cannot_blank x21 + W8 x6 + W9 legible[nothing] x4.   vLiftChildPos (both) 11F: beh 9 = the 9 lifted descendant POSITION rows.
  vLiftPos (both; the lifted element's position) 14F: beh 12 = lifted position rows (9 descendant + 3 body>* absolute).
  vLiftNotNotice (both; :not(.ls-guard-notice) -> *) 29F: beh 27 = cannot_blank x21 + W8 x6 (the notice printed on the nothing-to-print sheet).
  vLiftCond (both) 5F: beh 3 (classes rows; see above).  vLiftCondAll (both) 20F: beh 17 incl. W1 "Letter 100 %: prints 4 sheets, not 3" (the guard sheet on a DECK
     page), W2/W3/W4 deck tests, one-slide, + lifted classes x3.
 EARLIER LAW 1 mutants, still RED BY NAME: vForcePlain 44F / vPos 44F: beh 33 each = cannot_move_the_guard_off_the_sheet x9 + without_the_layer_the_position_force x3 +
  descendant position rows x12 + no-layer x9; vForceLayer 42F beh 11 (cannot_hide[out-ranks] x3, layer_alone x4, descendants-out-rank x4); vForceId 10F beh 4
  (without_the_layer_the_forced_guard[classes] + children no-layer classes x3); vFrameAlwaysCui 1F (W7-Unclassified[deck]); vLaunchAlwaysCui 3F (W6[launch-unclassified],
  W7-Unclassified[launch], W8[launch-unclassified]).
 v3 section 7's 13 (both modules), behavioural: m7in 8, mInk 10, mInkZone 3, mPG 45, mHide 19, mVis 102, mEmpty 31, mMark 1 (follows_the_pages_own_marking_switch),
  mGuardInk 133, mSel 4, mSelAsync 4, mIdHide 1 (without_the_layer_the_id_boosted_hide_copy_still_holds), mLayerHide 3. ALL RED BY NAME.
## 16:04-16:10Z — the REAL dialog (headed CfT 158 /opt/pw-browsers/chromium-1243, Xvfb, R-98 flags), archives served under python3.10 -I (uv 3.10.20,
 --no-browser --no-shortcut --port 0, fresh HOME, PATH=/usr/local/bin:/usr/bin:/bin). Driver written fresh: scratch/P-FIX3/dlg/run_arch.py (P-V1's is gone).
 HARNESS RED FIRST (lanep/dlg2/run_red.py, dlg/red.jsonl): scroll 0 None/Default 13/14 sheets bottom_text all 1; scroll 1400 None/Default bottom_text [0 x13]/[0 x14],
  blue_bands 0 — the harness SEES a lost bar.
 D2 (lanep/dlg2/batteries/P-guard.json, 17 rows) on c/pyzfix's archive (dlg/fix-d2.jsonl): 0 flake, 0 error.
  non-Chromium k3 / example / compare / empty onepager / empty launch x Letter None + Default: 1 sheet, mk 2, strips 2, notice 1, empty 0, src 0.
  lifted empty onepager / launch / compare (None): 1 sheet, mk 2, strips 2, notice 0, empty 1.   nojs k3 + nojs launch (Ctrl+P, Default): 1 sheet mk 2 notice 1.
  non-Chromium k3 FLIP (None): 1 sheet umk 2 notice 1.   lifted k3 flip A5 None: 3 sheets, umk 2 / strips 2 / src 1 each (the deck unchanged).
  "bad" = the reader's EDGE flag on every Margins None row (cut 0, text whole): the strips print to the paper's edge with no margin — as P-V1 measured (25 runs).
 HOSTILE rows (dlg/hostile.json, 5): body *{display:none} non-Chromium k3 None + launch None; body *{position:absolute;top:-300in} non-Chromium k3 Default;
  body *{display:none} lifted empty launch; body>*{position:absolute;top:-300in} lifted empty onepager.
  PRE-FIX archive (c/pyzref, css sha 40c53b94 = T before P-FIX3; dlg/ref-h.jsonl): 5/5 ONE sheet mk 0 umk 0 strips 0 (0 words; the Default row 8 words = the
   dialog's header/footer) — BLANK, UNMARKED, in the real dialog.
  FIXED archive (c/pyzfix; dlg/fix-h.jsonl): 5/5 ONE sheet mk 2 strips 2; notice 1 (guard mode) / empty 1 (lifted) — as the witnesses say.
 Other readers on T itself (docs/.git needed): audit_20260923_tst 3 passed 9 xfailed; audit_20260923_doc 1 passed 16 xfailed; intake_manifest 12 passed; state_docs 5 passed.
 c/fix2 (fresh copy of T == c/fix): test_lodestar_studio_browser 80 passed.
## anti-weakening (loop3-tests.diff vs P-FIX2's module, which == P-RV2's c/ref byte for byte): +218 / -9 lines; the 9 '-' are comment/docstring only (docstring
 bullet "the only position:static" -> "the guard ELEMENT's only"; the POSITIONING comment = TEXT-1; the force twin docstring's "stylesheet's only" -> "guard ELEMENT's
 only"). NO assert, parametrize list or constant removed or changed, except LAYER (two lines INSERTED, pin moved BY NAME, old text in a comment, R-182).
 Files changed since P-FIX2's tree (diff -rq vs c/ref0 over src tests tools lodestar .github .githooks pyproject): ONLY lodestar_studio.css + the guard module.
 c/fix2: test_lodestar_page_space_browser 76 passed (16:19Z). DONE; RETURN written 16:20Z.
