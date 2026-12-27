# PsX2-v RETURN — FIX-NEEDED (tests only) · 2026-12-07 21:47Z · wt/PsX2 @ 584fba9b (read and run only) · notes/PsX2-v.md · model: Fable 5.2

PRODUCT: nothing wrong found. Six producer sites, no seventh (grep). Scratch: scratch/PsX2-v/ (probes, out, mut/V1–V8, H, merge).

CHECKS THAT HOLD
1. Scope: base (487 lines) is a BYTE PREFIX of the file (700 lines; 0 removed, 213 added); fix.patch on the base == the file (cmp); tracked diff == ps-base.diff (cmp): PsX2 moved no src / TABLE byte.
4. Order: new tests alone "18 passed, 15 deselected"; whole "33 passed"; twice in one run "66 passed"; REVERSED "33 passed". H's code: "32 failed, 1 passed" (all 18 new by name).
5. One item: the four ONE lines are single string Constants (AST); read from H's EXPORT BYTES (pptx text, pdftotext) on my own one-item list / one-row pair and LODESTAR's four routes == typed; six export sha256 equal H vs build.
6. Gate: ruff "All checks passed!"; format "2025 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0. schedule_words "109 passed"; record_2_2 "22 passed".

MUTANTS (8 = cap; scratch copies, one file each, import printed under the copy)
V1 onepager_pdf .replace(" 1 items "," 1 item ") after the shared call: KILLED "2 failed" (one_item export[…deck_pdf], one_item page[timeline]).
V4 #opHost hands the whole list: KILLED "7 failed". V5 aliased import on the Compare page: RED "2 failed" (page shared[compare-1/2]; a false red, loud).
V6 #opHost escaped twice: KILLED "4 failed". V7 #opcHost unescaped: KILLED "4 failed".
V2 compare_pptx [:160] after the shared call: "33 passed" here; killed only by deck_exports old_bytes[pptx] (compare-056 long file names).
**V3 SURVIVES** — onepager_actions: the import of timeline_source replaced by a same-named module-level def (private f-string, "{n:,}").
**V8 SURVIVES** — onepager_pdf hands the WHOLE list on a deck only.
V3 and V8 (typed, gate-clean: ruff / format / mypy clean on the copy): source "33 passed", record_2_2 22, deck_exports 30, schedule_words 109, lodestar_server 197, progress_exports 167, pptx_roundtrip 73, onepager_page 10, deck_page 19 — ALL green.

DEFECTS
1. A same-named module-local copy passes the shared hold | V3 "33 passed" + 8 files; 1000-item list: pptx and pdf "· 1,000 items ·", H and the page "· 1000 items ·" | each of the six sites red BY NAME when the name its module calls is not the very object onepager_common.timeline_source / compare_source (identity, taken before a stand-in is set; no raising=False).
2. On a deck no PDF site's ARGUMENT is held (the stand-in takes *_args; no as-it-is control) | V8 "33 passed" + 8 files; 137-row list under the window: pdf "· 137 items ·", H's pdf, pptx and page "· 130 items ·" | test_on_a_deck_… also requires, with the shared functions as they are, the typed 130 line (POLARIS_LONG_TIMELINE / _COMPARE) at all four sites; red by name under V8 and its compare_pdf twin.
3. The block collides with wt/Ps's PRESENT test file (Ps-fix-v2's, 637 lines, 21 tests) | fix.patch applies (offset 150), ruff clean, run "4 failed, 35 passed" (…says_one_item_and_one_row…[4 sites]): LODESTAR_ONE_TIMELINE, LODESTAR_ONE_COMPARE, ONE_ROWS, ONE_PRIOR_ROWS, _ONE_ROUTES redefined with other values | the block's module-level names unique, so it is green appended to either file.
4. (minor) The stand-in's return is 69 / 68 chars and plain | longest line the file ever sees 146 (lens.out); V2 "33 passed" here; the Compare word for two 47-char names is 183 chars; only this file reads data-source — page-site twin DERIVED, not run | a stand-in return longer than any real line (> 300 chars), red at each site when cut or rewritten after the call.

FOR THE LEAD
- src is NOT byte-equal to wt/Ps's now: onepager.py, onepager_common.py, onepager_compare.py differ in comments / docstrings only (AST equal; wt/Ps moved 21:15Z, Ps-fix-v2's text fix); onepager_actions.py and TABLE equal.
- wt/Ps's file already holds a one-item hold of its own: PsX2's hold (b) doubles it; hold (a) is the new part.
- The file's top docstring still says "fourteen of the fifteen" (33 tests now).

UNVERIFIED: V3's twins at the compare sites and the pages (same _stand_ins line by reading); V8's compare_pdf twin; a page-site slice; the fixer's M01–M12 (testimony); browser files, lockstep.
