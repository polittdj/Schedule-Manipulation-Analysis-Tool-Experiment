# Pq-fix-v1 RETURN (15:07Z): FIXED (D1, D2). wt/Pq @ d20f393d, nothing committed. Only tests changed; src is untouched.

**Changed:** `tests/web/test_onepager_deck_page.py` (Pq's own file).
- D1: NEW `test_the_compare_link_listing_reads_the_deck` on compare-053 (K 2, 5 links).
  - The test computes N itself from `#opcPages`: a link counts as drawn only when its pred and succ keys are on one page. Printed: `pages 2 links 5 not drawn 2 page >= 2 2`.
  - It asserts the header "N of M"; "not drawn (see below)" == N; listed notes == the pages' unique notes, each once (2N); aria "these slides", never "this slide".
- D2: `test_law_1_the_pages_blob_is_text` now runs for `[timeline|compare]`. Compare uploads the marked list as prior and current and reads `#opcPages`. The assertions are unchanged.

**Red / green.** Mutants are in my own copies, `scratch/Pq-fix-v1/mV1..mV3`. Before the fix all three survived ("12 passed" each).

| run | result | the failure |
|---|---|---|
| V1 (`lay.links, lay.link_notes`) | "1 failed, 13 passed in 25.96s" | `::test_the_compare_link_listing_reads_the_deck`: '2 of 5' absent |
| V2 (no `k`) | "1 failed, 13 passed in 25.60s" | the same test: 'these slides' absent |
| V3 (no escape) | "1 failed, 13 passed in 24.97s" | `::test_law_1_the_pages_blob_is_text[compare]`: `52 == 47` |
| H copy | "12 failed, 2 passed" | the 2 that pass are the K=1 control |
| worktree | "14 passed in 23.48s" | — |

**Re-runs (wt, one at a time):** surface_uid 29 passed, change_log_complete 12, links_page 41, compare_page 18, onepager_page 10.

**Gate:** ruff check clean; format "1973 files already formatted"; mypy "no issues found in 195"; bandit exit 0; no .js touched. REBUILD NEEDED status is unchanged (no src change).

**Mutants:** 3.

**NUMBERS / LAW 1 for stage E:**
- Compare "N of M" is pinned (compare-053: 2 of 5).
- The `#opcPages` escape is pinned (`b` 47 vs 52).

**UNVERIFIED:** none.
