# D2e-fix-v2-r1 RETURN — STATUS: FIXED (D1, TEXT) · Opus 5.5 (R-54) · 2026-12-08 ~10:40Z
wt/D2e HEAD == H5 (7c0fed12); import printed under the worktree. No predecessor notes existed. Notes: notes/D2e-fix-v2-r1.md.

## D1 (TEXT) — FIXED
File: tests/reports/test_onepager_painters_render.py (D2e's own ADD-only block), ONLY the comment block above `PAIR_TASKS`.
Nothing else in any file changed; no code, no number, no pin moved.
- New words: the builder (`cc._task`) writes an actual start and 50 % on EVERY task, the project's summary and the target
  included, and no Stop; every 7th is SET to 40 % with a Stop; every 11th not a 7th SET to 100 %; "every other task — 94 of
  them — and the target keep the builder's 50 % with NO Stop". By hand: stopped 17 (span + mark), complete 9 (span, no mark),
  and a new bullet "in progress with NO Stop: the other 120 - 17 - 9 = 94 tasks and the target, at 50 % — ... NOTHING is drawn
  (LAW 2: no span, no mark, never percent x length); they count 0 in the totals below. The summary is at 50 % too: no summary
  is ever shaded, and it is not drawn". 26 / 17 / 121 unchanged.
- PROBE (executes each claim): scratch/D2e-fix-v2-r1/probe_d1.py <tree> — parses pair_xml (census per uid: percent, Stop,
  ActualStart, Summary), serves `pair(True)` / `pair(False)` and reads which drawn items carry `progress_x`, and checks the
  comment's sentences by regex against those facts.
  * RED before (unchanged worktree): "FAIL OLD 'in progress ... so 17 tasks' :: tasks in progress (0<pct<100, actual start),
    summary excluded: 112" + 8 NEW-claim FAILs (said=False, true=True) -> "RESULT: RED" exit 1.
    Census: slipped False AND True "Counter({'50': 96, '40': 17, '100': 9}) Stops 17" (== the defect's line).
  * GREEN after: all 9 checks PASS, "50%-drawn=95 of them shaded=0 shaded=26 (want 26)" [target drawn], "94 ... 0 ... 26"
    [target not] -> "RESULT: GREEN" exit 0.
  * TEETH of the probe's executed half: a scratch COPY (scratch/D2e-fix-v2-r1/mut, src+tests) whose `_done_part` shades
    percent/100 when no Stop -> "FAIL NEW nothing drawn ... shaded=95" / "shaded=94" -> RED exit 1; the same mutant reds
    `test_the_pair_is_what_this_module_says[target-drawn]` and `[target-not]` BY NAME ("2 failed in 3.53s") — T10's twin holds.
- Other copies of the false sentence: `grep -rn "7th task|multiples of 7|so 17 tasks|in progress (40" tests/ src/` -> only the
  new lines; test_lodestar_progress_page.py makes no such claim.

## RE-RUNS (one process at a time, worktree)
- tests/reports/test_onepager_painters_render.py ALONE: "62 passed in 29.12s"
- tests/lodestar/test_lodestar_progress_page.py (imports the pair): "79 passed in 93.02s"
- ruff check . "All checks passed!"; ruff format --check . "2069 files already formatted"; mypy src/ "Success: no issues found
  in 195 source files"; bandit -q -r src exit 0. R-52 (3): "launch" / "playwright" in painters_render: 0 / 0.
- No src change by me: REBUILD NEEDED status unchanged from D2e's (server.py, lodestar_studio.py/.js/.css — the lead's carry-in).

## NUMBERS / LAW 1 for stage E (Fable)
- RECORD only (no new number): the hand totals 26 finished parts / 17 marks / 121 runs (120 target not drawn) and the claim that
  the 95 (94 + target) 50 %-no-Stop tasks draw NOTHING (LAW 2) — executed here: shaded=0 of 95 / of 94.
## UNVERIFIED: none. OWNS-CHANGE: none. Memory: index read; no note bore on this fix; none used.
