# Pq-fix-v1-r1 RETURN (15:59Z): FIXED (D1, D2). wt/Pq @ d20f393d, nothing committed. Tests only; src untouched.

**Changed:** `tests/web/test_onepager_deck_page.py` (Pq's own). New constants `TIMELINE_LATER`, `LINKS_HELP`, `H_LINKS_HELP`.

**D1.** `test_the_compare_link_listing_reads_the_deck` RENAMED (its name was false once it held the Timeline) to `test_the_link_listing_reads_every_page_of_the_deck[timeline|compare]`.
- N computed by the test: a link is drawn only when its pred and succ keys share a page of `#opPages` / `#opcPages`.
- Printed: timeline-014 `pages 2 links 4 not drawn 3 later 1`; compare-053 `pages 2 links 5 not drawn 2 later 2`. Pinned (3, 4) / (2, 5).
- Asserts: header "N of M"; exactly N "not drawn (see below)"; every page's note listed once (2N); "these slides", never "this slide".

**D2.** NEW `test_the_links_help_says_which_links_are_drawn[timeline-008|compare-039|timeline-017|compare-053]` (K 1/1/2/2, asserted).
- The `<p class=muted>` after `#{p}LinksHead` (before `{p}LinkForm`) ends with "): " + R-31's sentence, exactly once.
- H's "every link you add is drawn on the slide" is in neither raw HTML nor text.

**Red / green** (own copies `scratch/Pq-fix-v1-r1/`, new file copied in):
| run | result |
|---|---|
| X1 / X3, old file (the gap) | "14 passed" each |
| X3 `list(lay.links)` | "1 failed, 18 passed in 25.15s" — `…every_page_of_the_deck[timeline]` ('3 of 4' absent) |
| X1 H's sentence | "4 failed, 15 passed in 24.80s" — `…links_help_says_which_links_are_drawn[` all four `]` |
| H copy | "17 failed, 2 passed in 23.74s" (2 = K=1 control) |
| worktree | "19 passed in 24.15s" |

**Re-runs (wt, one at a time):** surface_uid 29, change_log_complete 12, links_page 41, compare_page 18, onepager_page 10, resume_review 46, reports/links_resume 29 — all passed.

**Gate:** ruff "All checks passed!"; format "1973 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; no `.js`. REBUILD NEEDED unchanged from Pq (no src change).

**Mutants:** 2 (X1, X3).

**NUMBERS (stage E):** Timeline "3 of 4" on timeline-014 (its one drawn link on page 2). **Words:** R-31's sentence pinned, both programs, K 1 and K 2 (the operator may reword).

**UNVERIFIED:** none.
