# C-REVIEW-RETURN — independent carry-in reviewer of C' (lead A182). 2026-12-11T13:32Z. STATUS: NOT CLEAN (one gate red, lead ruling).
(1) ANTI-WEAKENING: 0 LOOSENED. progress_layout: 6 numeric witnesses -> None (6997/4136 x SSI prior/current, LTF2), each
MOVED-AS-RULED (R-95), old value in comment; 6 hand-computed replacements added (3951, 4074 x2; 1468, 3981) — re-computed by awk:
k, part, done-point dates equal. AST count of numeric done parts: SSI_WITNESSES 4->4, COMMITTED 5->5 (R-95 count holds). Census:
`got == want - stopped` with stopped from the TABLE (len 23 pinned). progress_exports: SSI_SPANS drops 3849/3858 (the 10, R-95
item 3; lane module asserts no Done part/mark in PPTX+PDF). deck_exports: F3 split (R-90 item 5) — moved case's put-back export
still equals the OLD digest; new bytes pinned; STRENGTHENED. schedule_read: docstring sentence + additions only.
(2) GATE on T: 64 of 65 files green; ruff/format/mypy(195)/bandit clean; pyz 2 lockstep reds (REBUILD NEEDED); in a rebuilt
COPY: pyz 36 passed, py310 11 passed.
RED (C'-caused): test_lodestar_page_space_browser.py::test_the_schedule_population_paints_spans_marks_and_runs
"(35, 20, 23, 0) / assert 0 >= 4". HEAD src: passed; T: failed. Its 4 'apart' witnesses were 3849/3858 on both SSI slides, which
C' unshades. Measured: mutant R2 (span tone by place) goes red on HEAD's real-file SSI cases, passes on T's; still killed by the
synthetic progress_browser test (2 failed). File not lane-owned -> lead rules (pin by name or a new real-file witness; probe: none
in the population today).
(3) Interactions with S/X (read): disjoint edits; restore never holds a schedule -> treated rows restore unshaded, no notice;
notice page-only, escaped, not printed, not in exports. NOTE: a pre-C' record restores shaded across a stop, silently.
UNVERIFIED: operator's file; R2 over the whole page_space file on T. Notes: notes/C-REVIEW.md.
