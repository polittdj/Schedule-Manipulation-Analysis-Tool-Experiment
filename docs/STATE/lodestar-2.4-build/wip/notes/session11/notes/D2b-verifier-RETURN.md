# D2b-verifier RETURN — status PASS (wt/D2b at e3c2e81 + uncommitted; nothing edited there, no git write)

DEFECTS: none.

RAN (import proven: `wt/D2b/src/schedule_forensics/__init__.py`):
- Files changed = the brief's OWNS exactly (oracle, painters docstring, population, page_space, NEW progress_oracle); `git diff -- src` 0 lines.
- RED on HEAD (archive `scratch/D2b-verifier/head` + new tests): progress file `25 failed, 1 passed` (no `schedule_cases`); with build population + `Expect.summaries` only: `23 failed, 3 passed` — reds name the missing kinds (`assert set() == {'progress_x'}`, `{'slack_text'}`, `{'summary_shaded'}`, `PROGRESS_FAULT_KINDS` AttributeError, done glyphs 0); the 3 greens are pins (data date x2, hand corner). Page-space new tests: `1 error` (population absent).
- GREEN on build: progress `26 passed in 1.09s`; page_space `187 passed in 75.20s`.
- Mutants (scratch copies, red by name): M1 floor → floor twin + is_clean[s2-floor]; M2 `<` cut → sliver[t/c], hand corner, six s3 first-day cases (9); M5 → crossing twin + dom_scene test; M6 (`progress_x > today`) → past-data-date[3-1],[3-10] (33 red). Own: A1 Compare read PRIOR dates → is_clean[c1], SSI (27 red); A2 percent×length in the rule → is_clean[s1…,c1,SSI] (27 red); parts literal UID 2 0.75→0.5 → hand_worked[s1×2]; LAW-1: S7 selects Owner, others plain → red by `S1<b>&"'` alone.
- Must-hold, one at a time: tripwire record_2_2 `22 passed`; deck `42 passed, 6 skipped` (Pa's six); date_run_rules 52; date_runs 92+1 skip; painters 100; legend_caption 31; label_drop 25; label_ghost 32; layout_rules 36; log_counts 13; progress_layout 99.
- Gate: ruff `All checks passed!`; format `1851 files already formatted`; mypy `no issues in 195`; bandit exit 0.
- Hand arithmetic of S1/S2/S3/S4/C1 parts re-done by me: agree; no superseded witness literal, no `_done_part`/`shade_part` in the new tests.

UNVERIFIED (not run by me): proto.py re-run; browser users (lodestar page_space/glyph_table, web page_space, painters_render); R-1 join (carry-in).
NOTE (not a defect): hand-corner docstring "Two calendar days 3/1-3/2" is a 1-drawn-day bar.
