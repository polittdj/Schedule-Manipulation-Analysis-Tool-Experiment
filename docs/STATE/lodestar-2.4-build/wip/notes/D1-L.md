# D1-L — stage L (the layout author): notes

RESUMED RUN. The first agent of this stage ("L layout: dates at the bar", transcript
`.../subagents/workflows/wf_f1213e81-87c/agent-a5fbc9c40a8eb3247.jsonl`) was killed by the container
restart of 2026-12-02 ~00:10Z. It had NOT written this file; its only notes are `build/D1-measure.md`
and the scratch work under `build/D1/`. This file is written by the resuming agent (started 00:16Z).

## STATE AT RESUME (00:17Z) — what was found on disk

- `wt-dates` (branch `wip/dates-2-4`, HEAD a5b80d2e): uncommitted
  `M src/schedule_forensics/reports/onepager.py` (sha256 f8d6b9d999def0c0…, mtime 23:40:25),
  `M src/schedule_forensics/reports/onepager_compare.py` (b99fcaea46bf69ef…, 22:44:33),
  `?? tests/reports/test_onepager_date_runs.py` (f5fb7756ee498c3f…, 23:53:15) — stage L's;
  `M tests/reports/page_space_oracle.py`, `?? tests/reports/test_onepager_date_run_rules.py` — stage O's
  (NOT mine, not touched).
- The three hashes equal the ones the dead agent printed after its last green run (00:06:33Z:
  `70 passed in 154.09s` with LODESTAR_PRISTINE_SRC and LODESTAR_PYTHON310 set) — TESTIMONY until re-run.
- `wt-pristine` clean at 78685917.

## IN PROGRESS / NEXT STEP

1. (now) read the whole diff of the two modules and the whole new test module (QC-2).
2. re-run: the new module (with pristine + 3.10), ruff / format / mypy, the mutants (`build/D1/mutants.py`),
   the measurement (`build/D1/measure.py` base + built, `compare.py`, `agree.py`).
3. write the sections below from what was RE-RUN; mark the rest "carried, not re-run".

## RE-RUN LOG (resuming agent; every line here was run by me, with the command)

- 00:17Z `PYTHONPATH=$S/wt-dates/src python -c "import schedule_forensics; print(schedule_forensics.__file__)"`
  -> `.../scratchpad/wt-dates/src/schedule_forensics/__init__.py` (the worktree, not the main checkout).
- 00:17Z `diff -rq wt-pristine/src wt-dates/src` -> only `reports/onepager.py` and `reports/onepager_compare.py` differ.
- 00:22-00:26Z GREEN, whole new module, pristine reference + real 3.10:
  `cd wt-dates && LODESTAR_PRISTINE_SRC=$S/wt-pristine/src LODESTAR_PYTHON310=/root/.local/bin/python3.10 PYTHONPATH=$S/wt-dates/src python -u -m pytest tests/reports/test_onepager_date_runs.py -q -p no:cacheprovider -rs`
  -> `70 passed in 182.60s (0:03:02)` (exit 0; log `build/D1/resume-green.log`).
- 00:27Z `ruff check` (3 files) -> All checks passed; `ruff format --check` -> 3 files already formatted;
  `python -m mypy src/.../onepager.py src/.../onepager_compare.py` -> Success: no issues found in 2 source files;
  `bandit -q` on the two modules -> exit 0.

NEXT: read build/D1/mutants.py, re-run the fast mutants (M01-M38), then the population mutants one at a time.

- 00:26Z all 38 FAST mutants of the predecessor re-run (`python -B build/D1/mutants.py $S/wt-dates $S/build/D1/mutant M01 ... M38`,
  log `build/D1/resume-mutants-fast.log`): 38 RED by name, 0 not red; 50 of 56 test functions seen red by them
  (the other six are the population / 3.10 / switch tests, which the P mutants cover).

## EDITS MADE BY THE RESUMING AGENT (00:35-00:45Z) — everything else in the three files is the predecessor's

1. `src/.../onepager.py`: the DATE_GAP comment only (no behaviour): it named Finish-to-Finish alone for the
   finish end (Start-to-Finish enters there too: `onepager_links._ENDS`), and it now says what the SHAFT does
   beside the head: "its vertical leg comes as near the edge as STUB_IN, 6 pt — one point inside a date that
   stands beside it" (measured: link_probe.py below).
2. `tests/reports/test_onepager_date_runs.py`:
   - `test_a_links_head_stands_in_the_gap_before_a_start_date` also pins the shaft's last vertical leg at 406
     (412 - STUB_IN), 1.0 pt inside the date's end (407). RED: mutant M40 (`STUB_IN = 9.0`) and M41 (the leg at
     `b - (STUB_IN + 3)`, the constant unchanged: `assert 403.0 == 406.0 ± 4.1e-04` at the new line).
   - the checker (`date_run_problems`) had 4 of its 20 rules with NO break that names them (QC-1: a named
     positive must be seen caught): "has no place", "no date run, but a run field is set", "its two inside
     dates are under 4 pt apart", "CURRENT dates beside the PRIOR ghost". Added: three entries in BREAKS, a
     both-inside bar ("Span") on the clean slide with its hand arithmetic, and the Compare breaks became ONE
     parametrized test of four named cases (`COMPARE_BREAKS`, `compare_break`) instead of one function of
     three asserts — so each goes red by its own id.
   - RED for all 20 rules: `python -B build/D1/resume/checker_mutants.py $S/wt-dates $S/build/D1/resume/checker`
     (log `build/D1/resume/checker-mutants.log`): each `out.append(...)` of the checker replaced by `pass` in a
     SCRATCH COPY of the test module -> exactly the break(s) naming that rule red (`1 failed, 69 passed`; the
     own-end rule `3 failed`), nothing else; green control of the unmutated copy `70 passed, 6 deselected`.
   - new product mutant M39 (two dates never share a bar) -> the clean slide's new "Span" lines and three
     more tests red.
   Fast subset now: `70 passed, 6 deselected` (was 64 + 6).

NEXT: re-run ALL fast mutants (M01-M41) at this final state, then P01 P02 P08 P06 P07, then P03 P04 P05
(each population mutant one pytest at a time), then the full module green, then the measurements.

- 00:36Z all 41 FAST mutants at the final state: 41 RED by name (`build/D1/resume-mutants-fast.log`,
  per-mutant red lists `build/D1/resume/red-fast-final.jsonl`).
- 00:36-00:40Z population mutants P01 P02 P08 P06 P07 (`LODESTAR_PRISTINE_SRC=$S/wt-pristine/src python -B
  build/D1/mutants.py $S/wt-dates $S/build/D1/mutant P01 P02 P08 P06 P07`; log `build/D1/resume-mutants-population-1.log`):
  P01 `1 failed in 64.02s` ("79 problem(s) on 55 slides ... its start date is 4.92 pt from item 10 ..., its own bar 5"),
  P02 `1 failed in 64.80s` ("163 problem(s) on 45 slides ... lies under its move's connector"),
  P08 `1 failed in 63.46s` (the branch census: 'start inside': (0, 800) ...), P06 `1 failed in 3.09s`, P07 `1 failed in 2.46s`.
- 00:40-00:46Z P03 P04 P05 (log `build/D1/resume-mutants-population-2.log`): P03 `2 failed in 123.89s`
  ("648 of 648 slides differ from 2.2", the pinned digest 6c581413... != e20e78d6...), P04 `3 failed in 122.67s`
  ("613 of 648 slides differ"), P05 `2 failed in 119.46s` ("132 of 648 slides differ").
  The scratch copy was restored after each (`diff -rq -x __pycache__ build/D1/mutant/src wt-dates/src` empty).

NEXT: the final green of the whole module (pristine + 3.10), then the CI-shaped run (no env: two named skips),
then the measurements (base / built / agree / air 0), the oracle probe, the existing-test reds.

- 00:46-00:49Z FINAL GREEN of the whole module at the final file state (pristine + 3.10 set):
  `76 passed in 180.85s (0:03:00)` (exit 0; `build/D1/resume-green-final.log`).
  sha256: onepager.py 70640d3032ff920d…, onepager_compare.py b99fcaea46bf69ef… (unchanged by me),
  test_onepager_date_runs.py 879463f107540553….

## MEASUREMENTS RE-RUN (00:49-00:58Z; instrument `build/D1/measure.py`, outputs under `build/D1/resume/`)

- `cd wt-pristine && PYTHONPATH=wt-pristine/src python -B -u build/D1/measure.py wt-pristine base resume/base.json` -> 648 slides, 40.90 s
- `cd wt-dates && PYTHONPATH=wt-dates/src python -B -u build/D1/measure.py wt-dates built resume/built.json` -> 648 slides, 44.54 s (+8.9 %)
- prototype over the PRISTINE tree: `... measure.py wt-pristine proto resume/proto-air0.json 0.0` and `... proto-air2.json 2.0`
- `python -B build/D1/agree.py resume/proto-air2.json resume/built.json` -> 648 slides, 13183 bars compared; slides that
  differ 0; bars whose runs differ 0; largest x difference 0.000e+00 pt. THE PROTOTYPE AND THE BUILD AGREE EXACTLY.
- the build with `DATE_AIR = 0.0` patched IN MEMORY (`resume/measure_with.py DATE_AIR=0.0 -- wt-dates built resume/built-air0.json`)
  against the contract-literal prototype (`proto-air0.json`): 648 slides, 13184 bars, 0 differ, 0.0 pt. So the ONE
  departure from the contract's packing sentence is that one constant.
- `python -B build/D1/compare.py resume/base.json resume/built.json` (saved `resume/compare-base-built.txt`) reproduces
  every number of the predecessor's "Final numbers" table in `D1-measure.md` (rows 16,813 -> 16,612; median label 8.72 ->
  9.14 pt; slides with rows left off 36 -> 37; rows left off 682 -> 678; three runs 12,158 of 13,183 bars = 92.2 %;
  G2 1,025; start beside 11,332 / inside 826; finish beside 10,436 / inside 1,722; both inside 198; complete bars
  with an inside date 455; name right 7,246 / left 3,540 / inside 1,958 / rows of its own 439).
- `compare.py resume/base.json resume/proto-air0.json` (saved `resume/compare-base-proto-air0.txt`) reproduces the STEP-1
  table (rows 16,597; G2 1,024 = 788 bar-too-short + 216 connector + 19 ghost-no-room + 1 own-mark-on-date).
  ONE number of the predecessor's prose is NOT reproduced: "40 [outside date runs with] another item's TEXT
  [nearer than their own bar]" — my run of the same instrument says 37 (16 Timeline + 21 Compare); the "2 ... SHAPE" is
  reproduced (1 + 1).
- link_probe.py (`build/D1/resume/link_probe.py`, mine): see FINDINGS.

NEXT: CI-shaped run (no env), the oracle probe, the existing-test reds (switch on / off), the 3.10/3.11/3.12 replay.

- 00:56-00:58Z the module AS CI RUNS IT (no pristine checkout, no python3.10 on PATH):
  `env -u LODESTAR_PRISTINE_SRC -u LODESTAR_PYTHON310 PATH=/usr/local/bin:/usr/bin:/bin PYTHONPATH=... python -u -m pytest tests/reports/test_onepager_date_runs.py -q -p no:cacheprovider -rs`
  -> `74 passed, 2 skipped in 119.69s`, the two skips by name (LODESTAR_PRISTINE_SRC is not set ...; no Python 3.10 here ...).
- 00:58Z O's oracle AS IT STANDS IN THE WORKTREE (sha256 d1c416315a89e177…; a MEASUREMENT, not my proof) over the built
  population (`build/D1/oracle_probe.py`): FAULTS none on 648 slides; advisories link_head_on_text 17 / 13 (Timeline /
  Compare), link_shaft_on_text 268 / 249. It does read the runs (644 runs in the first 24 slides) and has teeth on a
  built slide (a start date moved 3 pt toward its bar -> `date_run_not_beside_bar`). 2.2's advisories (31 / 18 heads,
  226 / 251 shafts) are CARRIED from the predecessor's run of the pristine tree, not re-run.
- 00:59-01:03Z the 27 existing `tests/reports/test_onepager*.py` files (list: `build/D1/existing-files.txt`) against the
  built tree, switch ON: `52 failed, 1136 passed in 232.73s` — the SAME 52 as the predecessor's list
  (`build/D1/resume/existing-on-red.txt`): test_onepager.py 3, _compare 2, _label_drop 3, _label_ghost 8, _layout_rules 2,
  _links_console 2, _links_resume 3, _painters_render 25, _window 4. `test_onepager_page_space.py` is GREEN.
- 01:03-01:07Z the same files against a scratch copy with `DATE_RUNS = False`: `1 failed, 1187 passed in 227.78s` — the
  one red is `test_onepager_window.py::test_without_a_window_the_slides_are_the_pristine_slides`, a digest of the WHOLE
  JSON; stripped of the ADDED_2_4 keys the four digests equal its four pins (re-run in memory, all four True).

NEXT: the 648-slide replay under Python 3.10 / 3.11 / 3.12; the inside-run / bar-height count; name the pyz reds.
