# HOT-CLOSE-REVIEW — reviewer of lane HOTCLOSE (POLARIS print hotfix close-out), session 17, lead A183. Model: Opus 5.5 (Fable spent).
T = $B/wt/HOT (READ-ONLY). Started 16:36Z.
## Progress
- read _COMMON-S17, _COMMON-S16, STAGE-RULES, A183 whole, A182 hotfix rulings (R-104,112,116,118,119,122,125,128,136), lane HOTCLOSE.md, HOT-CLOSE notes+RETURN.
- 16:37Z import proof: PYTHONPATH=T/src -> T/src/schedule_forensics/__init__.py; playwright 1.63.0. Print modules started in BACKGROUND -> scratch/HCR/print-modules.txt
- PATCH CHECK: a6e81648 archive + wip/HOT-unstaged.patch + HOT-untracked.patch (scratch/HCR/base, applied clean) vs T: the 7 patched
  tracked files cmp-EQUAL (SKILL.md, ci.yml, base.css, chartframe.js, printguard.js, both print modules); the wiring guard differs
  ONLY in docstring lines 2-13 (X-rv2-1). Every other changed file in T is in CLOSE's list (+ NEXT-SESSION-PROMPT closing line, flagged by CLOSE).
- X-rv2-1: new docstring TRUE against ci.yml (`check` = `run: echo "all matrix jobs passed"`, needs [.., print-marking]) and against the
  tests (if/shell/defaults/needs/continue-on-error keys; check has no if; floor run under bash). CLOSED.
- ADR-0568 read whole; claims spot-checked vs notes (each found): R-100 2-20/21 2-22/23; HOT-B no_top 2..23; HOT-V1 N3 2..24, 42 failed 30 passed,
  T-fs n 12 / M-fs n 11, deck 175 % 6 sheets 2/4/6 (HOT-V1:187, DESIGN-H-v3:40), B3 15 runs; v4-z175 n 43 (HOT-B, DESIGN-H-v3);
  HOT-FIX1B 20 px / 1380 / /help not clipped / 32 of 32 + 12; HOT-FIX2 n 26/37/12/11/26/26, I-T0 n 1, driver hung twice;
  HOT-V2 ruleset only `check`, 1.65.3 / 159, SCHEDULE DA, f258dcdc merge-tree CLEAN; floor 202 (FIX1B) -> 205 (FIX1B/RV1C) -> 211.
  CSS of rules H F Z B T U R G = base.css's added rules verbatim. Amendments 0565/0566: anchors exist (UNVERIFIED None line :133,
  "2-34 words" row :32, sysmon item :139; 0566 "It reads nothing of the page and sends nothing" :36).
- HANDOFF rotation: pointer block unchanged; one `# (prior)`; 5901 B; old top section demoted and found VERBATIM right after the
  archive's 2-line header; the rest of the archive == the old archive body. 1.0.319 + ADR-0568 in the top section; workaround present.
- LESSONS 4 entries / SESSION-LOG entry checked against R-114/R-117, R-120, R-123/R-124, R-135 and HOT-CLOSE's notes: supported.
- Wheel/installers: all nine say v1.0.319 (0 hits of 1.0.318), SF_MPXJ_REF 163d1942030851cae63bbf6cb50e8ed37795bb5a; test_installers 75 passed (lockstep green).
- LODESTAR claim: no base.css / printguard / chartframe in build_lodestar.py or src/.../lodestar/server.py on T nor on b738 (daee665). HOLDS.
  NOTE: ADR-0568 writes the path as `lodestar/server.py` (it is `src/schedule_forensics/lodestar/server.py`). Cosmetic.
- 16:42Z PRINT MODULES (background, alone): `211 passed in 285.64s` rc=0 (= floor 211). scratch/HCR/print-modules.txt.
- Gate, one file per run (scratch/HCR/gate.txt): tst 3p 9xf · state_docs 5 · standing_rules 7 · installers 75 · precommit 179 ·
  version_chip 4 · ui_scale 2 · airgap 5 · sec_hardening 9 · print_noprint 1 · static_cache 4 · action_pins 8 · lodestar_pyz 36 ·
  intake_manifest 12 · WIRING GUARD `1 failed, 9 passed` (see FINDING F1).
- Statics: ruff All checks passed · format 1488 already formatted · mypy Success 190 · bandit rc 0 · node --check printguard/chartframe OK · ci.yml parses.

## FINDING F1 (TEETH-class test defect: a FLAKY false red; PRE-EXISTING in wip/HOT-*.patch, from HOT-FIX1B; not CLOSE's)
`tests/guards/test_print_marking_ci_wiring.py::test_the_print_job_fails_unless_enough_tests_passed` is red 6 of 8 runs on T
(`1 failed, 9 passed`), 3 of 4 on the patch baseline (scratch/HCR/base). Mechanism, measured: `_pytest_output` writes the
scratch module twice to the SAME path (range(211) then range(210): same size 84 B) within the same second; pytest's
assertion-rewrite .pyc cache (`__pycache__/test_scratch_print_count.cpython-313-pytest-9.1.1.pyc`, written 16:44:19.83,
source re-written 16:44:19.94, mtime same second) is reused, so the "210" run prints `211 passed` and the job's check passes ->
assertion `one test fewer passed the job`. Control: PYTHONDONTWRITEBYTECODE=1 (inherited by the subprocess) -> 8 of 8 `10 passed`.
CI's `test` matrix runs a bare `pytest` (tests/guards included) and is in `check`'s needs: expect an intermittent red on the PR.
Fix candidate (lead's ruling; file outside CLOSE's list): `env["PYTHONDONTWRITEBYTECODE"] = "1"` in `_pytest_output`, or a fresh
sub-folder per call. UNVERIFIED: the T-ci mutants re-run after such a fix (they should stay red: the 210 run then reports 210).
## VERDICT: FINDINGS (1: F1). ADR-0568 / amendments / state docs / rotation / patch boundary / version: no TEXT or PRODUCT found.
