# Session 10 (A176) — the lead's spine (times read off `date -u`; testimony: check it against the tree and the API)

- 03:12Z session created; branch `claude/nice-fermi-vwsjau` checked out at `cc165f5` (= ls-remote). `get_session`:
  get_session read: THE LEAD DOES NOT RUN ON FABLE — every NUMBERS /
  LAW 1 line stays for a Fable turn (stage E, after 2026-12-10 05:00Z). Meter (CONTEXT_CEILING=400000): 38.8 % at the first turn.
  `pip install -e '.[dev,browser]'` exit 0; `uv python install 3.10` → 3.10.20 at
  `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`.
- Read whole: S9-lead.md, PLAN-R.md. Briefs read in part (D2a items 1-3, 8-11); the builders read them whole.
- B = `/tmp/claude-0/s/930919576845/scratchpad/build`: planR, planP, plan9 (= session8/plan9 + session9/plan9-rev's three files),
  COMMON-S8.md copied in. A175's `$B/scratch/` probes are GONE (old container) — agents told to re-run what they rely on.
- 03:15Z worktrees `$B/wt/{D2a,P0,D2t}` at `cc165f5`.
- THE LEAD'S RULINGS: `$B/planR/LEAD-RULINGS-A176.md` (copied to session10/ at the push). L-1 REVERSED: no summary shaded at any
  percent (ruling 24; RA-03); the carrier is the done part itself — `_done_part` = 1.0 for a complete non-summary non-milestone
  task, `shade_part(..., schedule=bool(item.shape))` shades a schedule's item ONLY from its done part, an Excel item at 100 % whole;
  the record's 12th cell also on complete rows ("1.0"); an 11-cell (2.4.0) record's complete tasks draw nothing. L-2, L-4, L-5, L-6,
  L-7 … L-12 YES; L-3 / L-14 built at default, the operator asked; L-13 stage F; RA-01 / RA-04 as folded.
- 03:16Z WORKFLOW `wf_5ab3c92a-a59` (task `wudgrci5m`) launched: G1 {D2a, P0, D2t}, each builder → verifier → fixer (fixer only on
  FIX-NEEDED), Opus at high effort; returns in `$B/notes/<id>-<role>-RETURN.md`.
- ~03:20Z THE OPERATOR ANSWERED (question box): key "Through the Stop date (Recommended)"; slides "One at a time, arrows
  (Recommended)"; daylight "Darker shade (Recommended)"; the screenshot question, in their words: **"round it to whole days for
  now."** → L-15 (appended to LEAD-RULINGS-A176.md 03:20Z, AFTER the builders started): the finished part snaps to the nearest whole
  calendar day on the drawn bar (half-up, integer arithmetic; a same-day bar whole or nothing); every witness value re-derived by
  hand in its test. The D2a builder started before L-15: its verifier reads the rulings first and must flag it; the fixer builds it;
  the lead then needs a SECOND verify of D2a.
- 05:4xZ carry-in worktree $B/wt/G1 (detached cc165f5). D2t: tests-only on old CSS "79 failed, 12 passed"; + CSS "91 passed"; cmp == wt/D2t.
  Spot-checked by hand: console lane-1 #5b9cf0 toward white -> #94BFF5; daylight lane-1 #2e5c9a toward black -> #1E3C64 (formula holds).
  P0: 3 test files copied; "42 passed, 6 skipped" (skips = "deleted by Pa"). P0 population 526 green / 122 red on old layouts = plan's
  531/117 less the five AT_THE_FLOOR cases (4.6 pt, UNVERIFIED that they fit at 5.0 until Pa).
- D2a verifier (agent ada88ed…) running a PRISTINE full regression (05:18Z start) to decide the browser timeout
  test_mutation_schedule_forms_left_to_navigate_are_counted "timed out: CURRENT loaded" (tree: failed once in the full run, passed x3 alone,
  passed inside tests/lodestar alone). Verifier's one gap: record test lacks a summary (behaviour proven OK by probe).
- Verifier finding (not a defect): cc165f5's reader refuses a D2a export with any complete task ("wider than eleven cells"); 2.4.0 binary UNVERIFIED.
- ~05:55Z workflow wf_5ab3c92a-a59 DONE: D2a FIXED (record test gains summaries UID 13 @100, UID 14 @40 w/ Stop; old 6 failed, mutants red).
  Browser hang REFUTED as D2a's: cc165f5 "rounds 50 ok 47 hangs 3"; D2a "rounds 30 ok 28 hangs 2"; load 0.02 s -> older race in the helper (cause UNVERIFIED).
  Pristine full regression (verifier): "4227 passed, 1 skipped, 2 deselected in 1276.52s".
- Lead read every changed src line of D2a (7 files). _stored_dates == instants' .date() -> L-15 days == drawn days (held).
- G1 carry-in: D2a tests on old src "114 failed, 16 passed"; + D2a src "130 passed"; 20 files cmp == worktrees.
  Archive rebuilt once in G1: 22e13190… -> 84990a69…, --check exit 0; 8 members changed = D2a 7 + lodestar_tokens.css (as PLAN-R said).
- Regression set + POLARIS² twelve launched in G1 (bg bea0mpcq2) -> $B/scratch/G1-regress.txt, G1-polaris12.txt.
- Second D2a verify launched (wf_c8449fa1-b16, task wfs7djye6): lens A rules/numbers (raw-XML oracle, every task), lens B tests/pins/mutants.
- 06:1xZ second verify DONE. Lens A FIX-NEEDED: (A) ZeroDivisionError — sub-second bar across midnight, int(total_seconds) den=0
  (cc165f5 reads such a file fine); (B) part rounds to 0.0 on a >2M-day bar -> zero span + legend + "0.0" cell the doors refuse.
  Oracle (Fraction, raw XML): 0 mismatches over every task of all 11 golden files; ~13,000 layouts 0 BAD; L-1.2 precondition holds;
  bool(current_derived) == CURRENT's shape on every path; no 2.4.0-written record refused (31). Lens B PASS: no assertion removed/loosened
  unnamed; Z1/Z2/Z3 unmoved, record diff = only '1.0' 12th cell on complete rows; SWITCH_OFF unmoved; 20 new mutants: 15 red,
  survivors MB MC MJ MU (+MK unreachable); py3.10 == 3.13; gate clean. F1: window-first-day tie decided by the 6th decimal.
- Rulings ADDENDUM written (L-15a microseconds + part>0; L-16 shade_shows in whole days); fix->verify workflow wf_32bc83a3-157 (task wuhhkulpp).
- G1 regression (bg bea0mpcq2) is of the PRE-fix D2a: informative only; must re-run after the fix is carried in.
- 06:25Z G1 PRE-fix regression: "4402 passed, 7 skipped, 2 deselected in 1281.03s" (7 skips = baseline 1 + P0 six "deleted by Pa"; pyz lockstep green after the rebuild); POLARIS² twelve "313 passed in 39.35s". Must re-run after D2a fix2.
- ~07:10Z fix2 workflow DONE (wf_32bc83a3-157): r1 FIXED (L-15a microseconds + part>0; L-16 whole days; tests), v1 FIX-NEEDED (tests:
  shade_shows truncate / half-even mutants survived), r2 FIXED (k-2-of-6 window case + off-grid half-a-day test), v2 FIX-NEEDED
  (tests only: X3 milliseconds mutant survived; X4 `part > 1e-6` survived — ABSURD inputs only, ACCEPTED, stage E).
  Golden-file oracle (Fraction, microseconds, no product import): TOTAL MISMATCHES 0 (v1 and v2 each, own oracles).
- LEAD added X3's cases myself (tests/reports/test_onepager_progress_layout.py: SUB_MILLISECOND x2 + the ms-tie test): mutant
  `// timedelta(milliseconds=1)` -> "3 failed" by name; `int(total_seconds())` -> 2 failed (the ms-tie lands 1.0 in whole seconds
  too: its docstring corrected to pin the ms mutant only). Tree: progress_layout + done_part "161 passed".
- G1 re-synced (4 files updated, file list unchanged), archive rebuilt: 1,749,902 bytes, sha256 da900884…, --check current.
  Static gate on G1: ruff "All checks passed!", format "1819 files already formatted", mypy "no issues in 195", bandit exit 0.
- Regression #2 on the FIXED G1 launched (bg blu69seku) -> $B/scratch/G1-regress2.txt, G1-polaris12b.txt.
- Meter 72.5 % (WARN_70) at ~07:15Z: after the push, write the hand-off; G2 goes to the next lead.
- 07:33Z regression #2 on the FIXED G1 (the pushed tree): "4433 passed, 7 skipped, 2 deselected in 1274.24s" (EXIT 0); POLARIS² twelve "313 passed in 38.11s". Carried into the branch checkout (21 files cmp == G1; archive --check current) and committed.
