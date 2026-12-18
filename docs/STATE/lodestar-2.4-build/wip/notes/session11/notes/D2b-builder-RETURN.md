# D2b-builder RETURN — status BUILT (worktree wt/D2b, HEAD e3c2e81, nothing git-written)

BUILT: `page_space_oracle`: `PROGRESS_FAULT_KINDS` (progress_field, progress_x, progress_legend, summary_shaded, slack_text, slack_legend) in `FAULT_KINDS`, `DONE_KINDS` glyphs (skipped by `_sweep`), `Shading`, `Scene.shading/t0/t1/legend`, `Expect.summaries`, `_progress_faults` (in `judge`). `page_space_population`: `ScheduleCase`, `schedule_cases()` (31 cases, all clean), `build_schedule()`. 4 new page-space tests; new `test_onepager_progress_oracle.py` (26). Painters: docstring only.

RED/GREEN: population `1 error` (no schedule_cases) → `64 failed` (no Expect.summaries) → green; progress file `23 failed, 3 passed` → `26 passed in 1.09s`; page-space `111 passed in 61s` (HEAD) → `187 passed in 70.46s` (+62 case params, +2, +12 kind cases). Pins moved: none.
TRIPWIRE: `test_record_2_2.py 22 passed in 2.22s`.
MUTANTS (scratch `scratch/D2b-builder/mut/`, red by name): M1 → floor twin + is_clean[s2-floor]; M2 → sliver[timeline/compare], hand corner, six s3 first-day cases; M3 → s3-k-2-of-6-rounds-down (both); M4 → ascii-minus twin; M5 → crossing twin + dom_scene test; M6 → past-data-date [3-1],[3-10] + is_clean[s1-data-date-3-10]. Teeth: parts off one k → 2 red; population 27 → 56 red; LAW-1 Owner selected → red by sentinel ALONE.
Dependents green: deck 42+6 skip (Pa's), date_run_rules 52, date_runs 92+1 env-skip, painters 100, legend_caption 31, label_drop 25, label_ghost 32, layout_rules 36, log_counts 13, progress_layout 99. proto.py: 21 rows rule-bad [], SSI 3600 layouts rule-bad 0.
GATE: ruff All checks passed; format 1851 formatted; mypy no issues (195); bandit exit 0. No src changed, no REBUILD needed. Renders: none.
QC-3 FELL: A12 (S7 sentinel on task 1 = selected Stage), A15 (C2 crossing twin moved to C1), my LAW-1 teeth used "ext:Text4" (Refused) — redone with ext:188743740.
UNVERIFIED: MS Project day-rounding (L-15); painters' DOM glyphs (D2p); browser users (lead's).
NUMBERS/LAW 1 for stage E: as the brief lists; sentinel string-walk.
FINDINGS: browser painters (D2c) must paint the slack run inside the label `<text>`; deck_oracle now runs the six kinds.
