# Z-fix notes (fixer of Z's test files)
- ZV-4 reproduced: grep -c 'test_an_answer_for_the_largest_pair' tests/lodestar/test_lodestar_schedule_page.py -> 0
- Lead's bound: searched LEAD-RULINGS-8.md, COMMON-S8.md, plan8/*, briefs/Z.md, S8-lead.md: NO bound stated. Brief: "ask, do not invent".
- Plan: do NOT add an invented bound to the test file; build the test in scratch parameterised on (bytes, seconds), prove red/green with Z-a's numbers as a stand-in, hand to lead.
- Draft test (scratch only): /tmp/claude-0/s/422178489013/scratchpad/build/scratch/Z-fix/t/test_weight_draft.py (+ /tmp/claude-0/s/422178489013/scratchpad/build/scratch/Z-fix/t/conftest.py). Bounds read from env LS_WEIGHT_BYTES / LS_WEIGHT_SWAP_S (stand-ins, NOT a bound).
  cmd: cd /tmp/claude-0/s/422178489013/scratchpad/build/wt/Z; LS_WEIGHT_BYTES=<b> LS_WEIGHT_SWAP_S=<s> PYTHONPATH=<src> python -u -m pytest /tmp/claude-0/s/422178489013/scratchpad/build/scratch/Z-fix/t/test_weight_draft.py -q -p no:cacheprovider --rootdir=/tmp/claude-0/s/422178489013/scratchpad/build/scratch/Z-fix/t
  * tree, 2000000/1.0: "1 passed in 9.92s"
  * tree, bytes 1000000: "AssertionError: 1,363,357 B > 1,000,000 B" "1 failed"
  * tree, swap 0.001: "one swap took 0.069 s > 0.001 s" "1 failed"
  * mutant LEFT_OUT_CAP=100000 (scratch/Z-fix/mut/src), 2000000/1.0: "assert 3335 <= (2 * 100)" "1 failed"; tree again "1 passed in 10.54s"
  * first draft imported LEFT_OUT_CAP from the product -> under the mutant the oracle moved with it; now TYPED 100.
- Test file NOT changed (no bound from the lead). Next: ruff on draft, whole-tree ruff/format, gate on Z's files, hand back.
- Gate (11:39Z): test_lodestar_schedule_page.py "505 passed in 33.47s"; whole-tree ruff "All checks passed!", format "1717 files already formatted"; git status: Z's three files only, unchanged by me.
- Draft ruff: E501 fixed; I001 outside the repo's config only (scratch dir is not under the repo's known-first-party) — order matches the test file's own imports once pasted. Draft green again "1 passed in 10.84s".
- UNVERIFIED: browser file and schedule_page.py helper not re-run (not changed); swap-time pin's stability on CI hardware; the bound itself (lead's).
- DONE: hand back.
