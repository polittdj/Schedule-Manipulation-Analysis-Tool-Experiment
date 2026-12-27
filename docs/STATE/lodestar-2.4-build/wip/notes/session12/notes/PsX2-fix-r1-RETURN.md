# PsX2-fix-r1 RETURN — FIXED (PsX2-v D1-D4, on top of Ps-v1-r2 D1; tests only) · 2026-12-07 22:12Z · wt/PsX2 @ 584fba9b · notes/PsX2-fix-r1.md · model: Fable 5.2

CHANGED: ONE file, `tests/web/test_onepager_source.py` — PsX2's appended block REPLACED by a new one (base 487 lines = byte prefix of the 780; patch -0 +293; sha 86a52183…). No base test edited. NO product byte: tracked diff == `scratch/PsX2/ps-base.diff` (cmp). Product defect: none found. None of the four verifier defects judged wrong.

BUILT (24 ids, six tests; every module-level name `X2_` / `_x2_`)
- SHARED-FUNCTION HOLD: `test_the_name_each_site_calls_is_the_shared_function_itself[6 sites]` (NEW — identity: the site function's own `__globals__[name] is onepager_common`'s; taken before any stand-in, also inside the three below; stand-ins set with no raising=False); `test_each_export_site_hands_its_renderer_the_shared_functions_own_return[4]`; `test_on_a_deck_…[4]` (NOW with the as-it-is line typed: POLARIS_LONG_TIMELINE / _COMPARE, 130, clock, program, all four sites); `test_each_page_writes_the_shared_functions_own_return_on_its_host[4]`. Stand-in returns 429 / 472 chars (longest real line the file sees: 146), outer + doubled spaces, five marks, the real lines' words.
- ONE-ITEM HOLD: `test_each_export_site_says_one_item_in_the_exports_frozen_words[4]`, `test_each_page_says_one_item_in_the_exports_frozen_words[2]` ("· 1 items ·", "· 1 rows ·", typed).

RED / GREEN on the final bytes (import printed first in every out file, `scratch/PsX2-fix-r1/out/`)
- build: "39 passed in 12.98s". H's code (archive of 584fba9b src): "38 failed, 1 passed" — 14 base + all 24 new by name.
- MUTANTS 12 (cap), scratch copies; the 15 base tests GREEN under every one; red BY NAME, new ids of the mutated site(s) only:
  M01-M04 private "1 item"/"1 row" f-string at onepager_pptx / _pdf / compare_pptx / _pdf: "4 failed, 35 passed" each (shared[site], on_a_deck[site], one_item export[site], one_item page[kind]); M05 #opHost, M06 #opcHost: "3 failed, 36 passed" (page shared[kind-1], [kind-2], one_item page[kind]).
  M07 (= V3, in H's EXACT words: act.timeline_source a same-named module def), M08 (act.compare_source): PsX2's old file "33 passed" → new "6 failed, 33 passed" (identity, shared, on_a_deck at both sites of the name). M09 onepager.py, M10 onepager_compare.py twins: old "33 passed" → new "3 failed, 36 passed" (identity[kind], page shared[kind-1], [kind-2]).
  M11 (= V8 + its compare_pdf twin): old "33 passed" → new "2 failed, 37 passed" (on_a_deck[…deck_pdf] "137 items", […compare_deck_pdf] "137 rows").
  M12 `[:160]` after the call at all SIX sites: old "33 passed" → new "12 failed, 27 passed" (shared[4], on_a_deck[4], page shared[4]).
- D3: wt/Ps's PRESENT file (0027ceeb…, 637 lines) on wt/Ps's present src, scratch snapshot: alone "21 passed"; + PsX2's old block "4 failed, 35 passed"; + the new block by fix.patch (offset 150) "45 passed in 13.20s", ruff clean. 20 names bound, none in either file; the 29 outer names read are the same statements in both.
- Order: new alone "24 passed, 15 deselected"; file twice "78 passed"; reversed "39 passed".
- H's own words re-read by probe: one-item pptx / pdf lines == the typed "1 items" / "1 rows"; the four actions on the deck hand the typed 130 lines.

RE-RUN (wt/PsX2, one file at a time): source "39 passed"; schedule_words "109 passed"; record_2_2 "22 passed" (tripwire); deck_exports "30 passed"; progress_layout "99 passed"; monolith_split_contract "88 passed"; guards precommit_blocklist "179 passed", round_site_ledger 3, audit_report_wp8 8; windowless_subprocess 15.
GATE: ruff check "All checks passed!"; format "2025 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0.
DELIVERED: `scratch/PsX2/fix.patch` refreshed (on the base == the worktree file, cmp). `git status --porcelain`: Ps's six paths only.

QC-3: nothing fell (out/q.out: six sites plain functions, identity True x6; a 373-char spaced, marked line passes the four real routes, the four deck actions and both pages' attribute whole; one session exports twice).

UNVERIFIED / FOR THE LEAD
- The cap could not hold 6 x 2 single-site copies AND V3 / V8 / the cut singly (24): M07/M08 reach two sites each, M11 two, M12 six (each red id runs ONE site). An INLINE exact-words f-string was not its own mutant: at 2, 3, 130 items it writes the G copy's bytes, whose stood-in ids are red at every site — DERIVED.
- By reading, not run: an import under another name (V5) is a loud false red at the identity; a `.strip()` after the call. No test sees a site that leaves the shared line only at an untested count.
- Top docstring still says "fourteen of the fifteen" (39 tests; append only). Hold (b) doubles wt/Ps's own one-item hold. Not run: browser files, lodestar_server, lockstep (no src byte moved).
- The relayed question (which model fixes): this step ran on Fable 5.2, in this session; the decision is the lead's.
