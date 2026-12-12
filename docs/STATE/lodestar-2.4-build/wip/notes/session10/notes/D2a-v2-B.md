# D2a-v2-B running notes (independent second verifier, lens B: tests' teeth, pins, mutants)
Scratch: $S=/tmp/claude-0/s/930919576845/scratchpad/build/scratch/D2a-v2/B
- $S/base = worktree of main checkout at cc165f5 + the tree's 7 test files copied in (src pristine)
- $S/mut  = worktree at cc165f5 + `git -C wt/D2a diff` applied + 2 untracked tests (cmp-checked identical to the tree)
- Tree untouched: `git -C wt/D2a diff | sha256sum` = ee13dd19…fee89a at start and end; `find wt/D2a -newer $S/tree.diff` printed nothing.
- Import proofs: base -> $S/base/src/schedule_forensics/__init__.py; mut -> $S/mut/src/...; each mutant -> $S/m/<name>/src/... (mutants.out)
- Local python is 3.13.18 (`python -V`), NOT 3.11: py311.out is a 3.13 run.

## Red/green per file (runfiles.sh; out-base/, out-mut/)
base (cc165f5 src + tree tests) / tree src:
 progress_layout 71 failed, 1 passed / 72 passed   (base PASS: test_a_change_of_slack_alone_changes_no_status — brief-named pin)
 done_part       43 failed, 15 passed / 58 passed (base PASS: the 15 test_every_percent_the_reader_takes_restores_exactly — guards)
 deck_fallback   6 failed, 22 passed / 28 passed
 schedule_model  1 failed, 5 passed / 6 passed
 window          1 error (collection: op.ADDED_2_5_ITEMS) / 15 passed
 payload_sched   2 failed, 92 passed / 94 passed
 date_runs       2 failed, 89 passed, 2 errors / 92 passed, 1 skipped
[prior schedule alone] red on base ONLY by `AttributeError: 'OnePagerItem' object has no attribute 'done_part'`; with that one line
removed (scratch copy) on base: "2 passed" (it + mixed[prior]).
## Digests
zprobe.py (pristine strips ADDED_2_4 only): base and tree both print
 Z1 37b1018de4cc18e7 41922ce8f65c9633 816c7a264841f828 / Z2 46e139dce66f7658 4c30593e0d8f56e8 dcb98e1ad6ead404 / Z3 46e139dce66f7658 9f8edb0bfd8908e2 4c3bc68ce820be15
record diff base->tree of session-payload _timeline()/_pair(): only "ROW+1 … added ['1.0'] row ['2', '1', '100', 'task']" x3 (timeline list, compare prior, compare current).
LODESTAR_PRISTINE_SRC=$S/base/src: test_switch_off_is_the_pristine_checkout PASSED, _pinned_2_2_population PASSED ("4 passed, 89 deselected").
popprobe: "population 648 layouts with a non-default ADDED_2_5 value 0 …legend entry 0"; red twin (shade_part -> 1.0): "648 … 648".
test_record_2_2.py: "22 passed".
## Literals: literals.py "literals checked 26 mismatches 0"; red twin (no +1/2): "mismatches 4".
## Mutants (20): see mutants.out. Survivors: MB, MC, MJ, MK, MU. Probes: survivors.py, overflow.py, edge.py.
## py3.10: py310.out == py311(3.13).out past the version line ("IDENTICAL").
## Gate (tree, no caches written): ruff check "All checks passed!" exit 0; ruff format "1816 files already formatted" exit 0;
 mypy "Success: no issues found in 195 source files" exit 0; bandit exit 0.
## Worktrees $S/base and $S/mut removed (`git worktree list | grep -c D2a-v2/B` -> 0).
