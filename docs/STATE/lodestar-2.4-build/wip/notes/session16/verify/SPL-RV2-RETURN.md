# SPL-RV2-RETURN — re-verify after fixer 2, lane SPL (C', LAW 2) — PASS. REBUILD NEEDED. 2026-12-11T12:37Z
(a) Fixer 2's diff (pre = e0a0c215 + its start patch, sha 126b8854 = SPL-V2's tree): only schedule_read.py, test_schedule_splits.py,
test_schedule_read.py. src: OverflowError -> calendar not allowed (F1); `_one_entry_a_date` form B (R-124); docstrings. Tests: additions,
docstring lines, `_YEARLY_21` moved verbatim; ONE pin moved by name (_ALLOWED -> _NOT_ALLOWED "…a holiday range and a holiday in it", R-124).
No assert deleted or loosened; nothing beyond R-121/R-124.
(b) SPL-V2's 31 mutants (its table exec'd verbatim) on my copy: 30 RED BY NAME; T-A M6, T-B M13, T-C M23 each red by the new test names.
M33 SURVIVES = EQUIVALENT: D00 (R-124 rule removed) 19 red; D33 (M33 x rule removed) 21 = D00 + exactly the two T-D tests.
(c) F1: no raise (overflow.py, intake.take -> schedule). F2: V1 WITHHELD (MPXJ STOP). Fixer's 8 fuzz survivors: HIDDEN 0 of 8 (pre: 8 of 8),
MPXJ re-run. My attack on form B's "alike key" (range vs one-day expansions, 15 cases): HIDDEN 0.
(d) Guard 3: 72 files / 28,173 tasks, OTHER 0, refused 0; head dump byte-identical to SPL-V2's; _refuse_unread_assignments AST =,
pin present, G14 unedited. Guards 4/6: hand 124 = code 124, mismatch 0; HF_updated2 187 split, unshaded. Guards 1/2: splits 243 passed,
no skip (regeneration ran). Guard 5 / built route: carried (web unchanged).
(e) Gate: 11 files green; pyz 2 lockstep reds; ruff, format, mypy (195), bandit 0 clean; 3.10 == 3.13, std-lib only.
UNVERIFIED: MS Project's own reading; operator file; archive not re-driven; fuzz not re-run whole.
lead_ruling_needed: none. Notes: notes/SPL-RV2.md; scratch/SPL-RV2/.
