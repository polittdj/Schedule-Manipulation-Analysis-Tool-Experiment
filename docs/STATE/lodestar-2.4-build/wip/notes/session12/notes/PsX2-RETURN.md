# PsX2 RETURN — FIXED (Ps-v1-r2 D1, tests only) · 2026-12-07 21:25Z · wt/PsX2 @ 584fba9b · notes/PsX2.md · model: Fable 5.2

CHANGED: ONE file, `tests/web/test_onepager_source.py` — a block APPENDED (base 487 lines is a byte prefix of the 698; patch -0 +187). No existing test edited. NO product byte: tracked diff == `scratch/PsX2/ps-base.diff` (cmp). Product defect found: none.

BUILT (18 ids, five tests; the six sites each by a test id of its own)
- SHARED-FUNCTION HOLD — stand-ins for `timeline_source` / `compare_source` (in `onepager_common` and under the site module's own names) returning a line with the five marks:
  `test_each_export_site_hands_its_renderer_the_shared_functions_own_return[4]` (LODESTAR's routes; control: unpatched hands the typed line);
  `test_on_a_deck_each_export_site_hands_its_renderer_the_shared_functions_own_return[4]` (K >= 2);
  `test_each_page_writes_the_shared_functions_own_return_on_its_host[timeline|compare x 1|2]` (word == the return, written html-escaped).
- ONE-ITEM HOLD — lines typed by hand in H's words ("· 1 items ·", "· 1 rows ·"):
  `test_each_export_site_says_one_item_in_the_exports_frozen_words[4]` (LODESTAR's routes, window 3/6..3/31 leaves 1 of 4);
  `test_each_page_says_one_item_in_the_exports_frozen_words[timeline|compare]` (a one-item list / one-row comparison: page, pptx route, PDF action).

RED / GREEN (every run prints the imported tree first; `out/final_*.out`)
- build: "33 passed in 12.29s".
- H's code (archive of 584fba9b src, scratch): "32 failed, 1 passed" — 14 old + all 18 new by name (the 1 = the control). The four one-item EXPORT ids hold `handed == typed` on H and fail only at their last assertion (no shared function): by design — H's f-strings are the frozen words.
- MUTANTS 12 (cap), scratch copies, one file changed each, all 15 OLD tests GREEN under every one, RED BY NAME in the new block:
  G ("1 item"/"1 row") — M01 onepager_pptx (= X2), M03 onepager_pdf, M05 compare_pptx, M07 compare_pdf: "4 failed, 29 passed" each (shared[site], on_a_deck[site], one_item export[site], one_item page[kind]); M09 #opHost, M11 #opcHost: "3 failed, 30 passed" (page shared[kind-1], [kind-2], one_item page[kind]).
  W (H's exact words) — M02, M04, M06, M08: "2 failed, 31 passed" (shared[site], on_a_deck[site]); M10, M12: "2 failed, 31 passed" (page shared[kind-1], [kind-2]). A W copy is seen by the shared hold alone.

RE-RUN (wt/PsX2, one file at a time): schedule_words "109 passed"; record_2_2 "22 passed" (tripwire); deck_exports "30 passed"; progress_layout "99 passed"; monolith_split_contract "88 passed"; guards precommit_blocklist "179 passed", round_site_ledger 3, audit_report_wp8 8, windowless_subprocess 15.
GATE: ruff check "All checks passed!"; format "2025 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0.
DELIVERED: `scratch/PsX2/fix.patch` (applied to the base == the worktree file, cmp). `git status --porcelain`: Ps's six paths only.

QC-3: nothing fell (probe `out/q.out`: the four names are the shared functions; a stand-in reaches each site and both real renderers; a page-only stand-in does not move the export; the state's window is read live; one-item lines on H's code are "1 items" / "1 rows").

UNVERIFIED / FOR THE LEAD
- Top docstring's "fourteen of the fifteen" now means the first fifteen of 33 (not edited: append only).
- A site that calls the shared function then rewrites its return: not run (cap spent).
- Not run: browser files, lodestar_server, pyz / installer lockstep (no src byte moved; Ps's REBUILD NEEDED stands).
- Ps-v1-r2's D2 (comment / docstring statements in product files) is still open — not in this brief.
