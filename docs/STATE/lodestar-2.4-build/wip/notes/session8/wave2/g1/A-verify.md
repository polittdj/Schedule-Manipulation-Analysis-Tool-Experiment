# Notes A-verify (independent verifier of sub-stage A) — started 06:09Z
- ownership: git -C wt/A status --short -> M lodestar_actions.py, M test_lodestar_schedule_actions.py, M test_lodestar_studio_schedule_controls.py (all OWNED)
- scratch built/ = cp of wt/A; pristine/ = archive e5ebd71a. import proven (see below)
- RED: red/ = pristine src + built's two test files: `pytest test_lodestar_schedule_actions.py test_lodestar_studio_schedule_controls.py` -> "30 failed, 63 passed in 30.01s" (every new test red but clearing[both-lists] HOLD; each moved pin red); reasons spot-read (--tb=line): unmapped sentences, label None for 18 digits, change shown, pass vs warn, "fields changed".
- GREEN: built/ same two files -> "93 passed in 30.24s"
- MUTANTS (tools/mut.py + tools/muts1.json, copies in scratch/A-verify/mut; run on actions + C-core files; log mut1.log):
  killed by name: M1 {1,17} (2 failed: eighteen_digits, survives_every_export), M2 {1,19} (2), M3 timeline ignores replaced (3),
  M4 other slot first (2: [beside-a-schedule], not_held), M5 restored passes nothing (2), M7 OFF refused (1: count_a_day...),
  M8 warn on one side (1: target_is_set...), M10 any->both schedules (2: [one-slot],[mixed]), M11 clear sentence not rewritten (3), M12 label+key (8).
  SURVIVED: M6 (drop target condition in _two_day_lengths) = EQUIVALENT (no target -> per_day 0 both -> same_slack_day True; lodestar_schedule.py:50,850).
  SURVIVED: M9 (re-order not detected in _kind) -> "93 passed". Probe tests/lodestar/test_zz_verify_probe.py in scratch probe/: extras (PHASE,AREA)->(AREA,PHASE,WIDER):
   built "CURRENT schedule fields changed"; M9 "CURRENT: a field added"; remove+reorder built generic, M9 "CURRENT: a field removed". => GAP (log label untested for add/remove+reorder).
- xlsx 18-digit target: sheet8 B17/B31 inlineStr text cells (no 15-digit precision loss). JS does not read the target (grep).
- GATE on built/: bounds "12 passed in 1.46s"; schedule+task0+payload+deck_fallback+record_2_2 "179 passed in 14.11s"; tripwire "22 passed in 2.56s";
  POLARIS² pages "69 passed in 13.96s"; server+studio_api first "34 failed, 165 passed, 1 skipped" = MY COPY lacked 00_REFERENCE_INTAKE (".mpp never reached the converter",
  FileNotFoundError Jacked Up Schedule 1.mpp) -> symlinked main tree's intake -> "200 passed in 35.38s".
- CENSUS: built -x -> "1 failed, 2 passed in 17.66s" at _let_go_session:829 (doc None); pristine "92 passed in 22.15s"; built copy census4/ with range(8)->range(4) "92 passed in 23.19s".
  Diagnosis CONFIRMED by reading :818-834 (re-drops keep MAP -> the 4 mapping calls are no-step -> 6 steps not 10).
- lint on built/: ruff check "All checks passed!"; format "860 files already formatted" (copy lacks docs/); mypy "Success: no issues found in 195 source files"; bandit exit 0.
- archive rebuilt IN MY COPY: "wrote lodestar/LODESTAR.pyz (1,694,016 bytes, 59 members)"; test_lodestar_pyz first "2 failed, 34 passed" = copy lacked .githooks (FileNotFoundError) -> symlinked -> "36 passed in 13.38s";
  py310 (LODESTAR_PYTHON310 set) "10 passed in 11.26s"; builder's probe310.py under 3.10.20 vs my pyz: replace keeps fields, "CURRENT: a field added", 18-digit target warn + both sentences, "Driving-slack target cleared", "Both schedules cleared | Both schedules cleared."
- V3 interpretation probe: Excel list beside empty slot -> compare clear label "Both lists cleared" (brief literal: "Both slots cleared"); empty+empty -> no step. NOTE for lead.
- stale comment lodestar_actions.py:373-375 ("starts from that slot's fields" — now the replaced doc's first). NOTE.
- No markup touched -> no renders. No new route -> no Cache-Control check needed.
## VERDICT: PASS-WITH-ISSUES (census red needs census owner's range(8)->range(4); gap M9; notes V3 interp + stale comment)
