# P-FIX3 RETURN: lane P loop 3 fixer (Opus 5.5, effort high), session 19, 2026-12-17 ~16:20Z. Notes: notes/P-FIX3.md. Scratch: scratch/P-FIX3/
STATUS: DONE. PRODUCT-1 is built. lead_ruling_needed: none. Two LEAD NOTES are below; neither is a STOP.

CHANGED in T (wt/PB), and nothing else: src/schedule_forensics/web/static/lodestar_studio.css (the guard block only: +47 / -2 lines) and
tests/lodestar/test_lodestar_print_guard_browser.py (+218 / -9 lines; every '-' line is a comment or docstring line). No Python, JS, colour or token line changed.

THE FIX (CSS):
- Guard mode gets the guard's CHILDREN force in the element's three copies. Each copy excludes .ls-guard-empty:
  - plain: `html:not(.sf-print-marks) body>.ls-print-guard>:not(.ls-guard-empty){display:block!important;position:static!important}` (0,3,2)
  - id-boosted: the same selector with `:not(#ls-print-guard)`, display only (1,3,2)
  - @layer: inside the existing block, display only
- Lifted, nothing to print (W8):
  - the guard element rule gains `position:static!important`.
  - `.ls-print-guard .ls-guard-empty{display:block}` is replaced by
    `<the same body condition>>.ls-print-guard>:not(.ls-guard-notice){display:block!important;position:static!important}` (0,6,2).
- The block comment is updated.

RED on the pre-fix tree, then GREEN:
- The new witnesses ran on c/w, which is T plus the new module with LAYER reverted in that copy only. 67 of 67 were BEHAVIOURAL reds, each one blank sheet ("the sheet reads ''", 0 strips):
  - `cannot_hide_or_move_the_guards_bars_and_notice`: 28 (7 descendant shapes x deck, one, launch, empty, with the layer)
  - `without_the_layer_the_guards_children_still_hold`: 18
  - `cannot_blank_the_nothing_to_print_sheet`: 21 (lifted launch, empty, compare-empty; includes body>* absolute)
- On c/fix (a copy of the fixed T):
  - guard module: 158 passed (83 + 75 new: the witnesses above, 7 mutation twins, one anchors-once test)
  - sheets module (W1-W5): 18 passed
  - page_hygiene (the colour census): 13 passed
  - launch 5, progress_page 83, server 197, schedule_controls 51, summary_fit 5, airgap 5, studio_browser 80, page_space_browser 76 passed
- In the REAL DIALOG:
  - The harness was proved red first: run_red.py at scroll 1400 gives bottom_text [0 x13].
  - Pre-fix archive: 5 of 5 hostile rows print ONE BLANK UNMARKED sheet (mk 0, strips 0).
  - Fixed archive: the same 5 rows print marked twice, with the notice (guard mode) or the empty sentence (lifted).
  - D2, 17 rows on the fixed archive (python3.10 -I): 0 flakes. Every guarded sheet has mk 2, notice 1, empty 0. Every lifted empty page has empty 1, notice 0. The flip row reads umk 2. The lifted k3 flip A5 deck still prints 3 sheets, each with umk 2 and src 1.
  - The reader's "edge" flag fires only at Margins None, with cut 0, as P-V1 measured.

MUTANTS (copies of T): all RED BY NAME, behavioural.
- New mutants:
  - vChildPlain: 21. vChildPos: 21. Both are the descendant POSITION rows, with and without the layer.
  - vChildId: 3, the no-layer classes rows.
  - vChildLayer: 4, the two-id rows.
  - vToggle, vToggleId, vToggleLayer (the copy's `:not(.ls-guard-empty)` dropped): 86 / 72 / 60. Each includes W6[deck-*]: the "Nothing on this page prints…" sentence then prints on a guarded deck.
  - vLiftChild: 18. vLiftChildDrop: 31 (includes W8 x6). vLiftChildPos: 9. vLiftPos: 12. vLiftNotNotice: 27 (includes W8 x6).
  - vLiftCond: 3 (classes rows). The condition is also the rule's specificity. The "shows on a deck page" half is EQUIVALENT for the child rule alone, because the guard element is display:none on a lifted deck; the sheets module stays 18/18 green under this mutant.
  - vLiftCondAll (the condition dropped from every lifted rule): W1 red, "Letter 100 %: prints 4 sheets, not 3", plus the other deck tests.
- Earlier mutants, all still red:
  - vForcePlain 33, vPos 33, vForceLayer 11, vForceId 4, vFrameAlwaysCui 1, vLaunchAlwaysCui 3.
  - v3 section 7: m7in 8, mInk 10, mInkZone 3, mPG 45, mHide 19, mVis 102, mEmpty 31, mMark 1, mGuardInk 133, mSel 4, mSelAsync 4, mIdHide 1, mLayerHide 3.
- P-RV2's mut2.py refuses vForcePlain and vPos on the new tree: its post-assert expects no position:static to be left, which is false by design now. Those two mutants were run with P-RV1's mut.py, whose exact anchors still count 1.

TEXT-1, the POSITIONING comment, reworded. It now names what is held and, as NOT held, these limits. Each was measured on c/fix by probe_lim.py: 14 rows, 0 misses.
- A position rule on the guard at or above (0,2,2) moves it off the sheet. A tie loses to the later page rule, and one id is enough.
- A visibility:hidden rule at or above (0,2,2) on the guard or its children blanks it (NOTE-B). Visibility rules at (0,2,1) and (0,0,1) are held.
- The W8 sheet is held by ONE unlayered copy, (0,5,2) on the guard and (0,6,2) on its children. One id beats it, for display and for position.
- "as on POLARIS" is replaced: POLARIS has NO position force at all (P-RV2 NOTE-1).
- P-FIX2's twin docstring is kept, with one word narrowed ("stylesheet's only" became "guard ELEMENT's only"), because the fix made that sentence false. The module docstring bullet got the same narrowing.

LEAD NOTE 1 (scope; not a STOP): the lifted W8 rules changed too.
- The brief's "empty-page case where .ls-guard-empty must show" exists only on the lifted sheet.
- `body *{position:...}` also matches the guard ELEMENT, so the lifted element needed `position:static!important`.
- That also closes `body>*{position:absolute;top:-300in}` on W8. This is TEETH-A's class on the lifted path: it was BLANK on T (probe3 x3; the real dialog's pre-fix row) and no earlier lane had measured it.
- Same file, same block, no normal-print change (W8, W9, D2 green).

LEAD NOTE 2: the LAYER pin was MOVED by name. Its old text is kept in a comment, with R-182 as the reason, because the layer block now holds the children's copy. NO_LAYER therefore drops that copy too, as a browser without @layer would.

NOTE-A (not built, not in the brief's shapes): a descendant FORCE-SHOW, `body *{display:block!important}`.
- In guard mode it prints the notice AND the "Nothing on this page prints…" sentence, still marked twice. This was already so on T.
- On a lifted k3 deck it prints 11 sheets with no text at all (LODESTAR's own body.ls-app *{visibility:hidden}) plus the 3 marked slides. No unmarked text.

REBUILD NEEDED at carry-in: the CSS ships in LODESTAR.pyz.
- On T, test_lodestar_pyz shows the 4 lockstep reds.
- On a copy with the archive rebuilt ("1,962,306 bytes, 60 members", css member == src): test_lodestar_pyz 36 passed, test_lodestar_py310 11 passed.
- The wheel and the installers are already stale from P-B.

GATE on T:
- ruff check . "All checks passed!"; ruff format --check . "2505 files already formatted".
- mypy src/ "Success: no issues found in 195 source files"; bandit -q -r src exit 0.
- On T itself: audit_20260923_tst 3 passed 9 xfailed; audit_20260923_doc 1 passed 16 xfailed; intake_manifest 12 passed; state_docs 5 passed.

UNVERIFIED:
- Real non-Chromium browsers: the witnesses simulate one in Chromium 158.
- A physical printer's unprintable edge at Margins None.
- The full pytest suite: not run; the files named above were.
