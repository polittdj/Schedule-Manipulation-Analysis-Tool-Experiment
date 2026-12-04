# ADR-0560 — The documented `node --check` gate fails on any broken file: one file per call, and the loop's exit status is the verdict (A0923-TST-001)

**Status:** Accepted · **Date:** 2026-12-04 · **Repairs:** A0923-TST-001, part of repair unit U18
(`docs/STATE/AUDIT-2026-09-23-REPAIR-PLAN.md`). U18's other seven findings stay open · **Relates:** ADR-0344
(the `full-gate` skill, bought partly for "`node --check` on a glob") · ADR-0347 (the gate runs what CI runs)

## Context: the gate step could not fail

The operator's brief (2026-12-04): `node --check a.js b.js` exits 0 when `b.js` is broken, because node checks
only its first script and hands the rest to it as arguments. CLAUDE.md's Commands block documents
`node --check src/schedule_forensics/web/static/*.js`. Re-measured here on node v22.23.5, in a throwaway tree
holding `a_ok.js`, a broken `m_bad.js` and `z_ok.js`:

| Command form | Where it stood on `main` @ `5b907599` | Broken file in the middle | Broken file last |
| --- | --- | --- | --- |
| the glob, `node --check …/static/*.js` | CLAUDE.md:189 · steward SKILL.md:98 · REPO-INVENTORY.md:474 | **exit 0**, file never named | — |
| per-file loop ending in an echo of "JS FAIL" plus the file name | full-gate SKILL.md:56 · qc-checker.md:30 · ui-change SKILL.md:89 | **exit 0**, file named | **exit 0** |
| per-file loop ending `\|\| exit 1` (the brief's example; the repair plan's U18 fix) | — | exit 1 | exit 1 |
| the same loop inside a subshell `( … )` (adopted) | — | exit 1 | exit 1 |

A clean tree exits 0 under both loop forms. A glob that matches nothing makes bash pass the pattern itself, so
node fails and the gate fails closed (exit 1). On the real tree the glob checked only `a11y.js`, the first of
69 files in glob order. Run one file at a time, all **69 of 69** pass. So no syntax error was hiding, but every
earlier "`node --check` exit 0" written after a glob run verified one file.

## Decision

1. **One canonical gate line** wherever a session takes the gate from:
   `(for f in src/schedule_forensics/web/static/*.js; do node --check "$f" || exit 1; done)` in CLAUDE.md:189,
   full-gate SKILL.md:56, qc-checker.md:30, ui-change SKILL.md:90 and steward SKILL.md:98. REPO-INVENTORY.md:474
   carries the same copy, and its line 789 now describes the loop. full-gate and ui-change explain both traps in
   prose: the glob checks only the first file, and an echo loop names the file but still exits 0.
2. **The subshell is deliberate.** A bare `exit 1` closes the shell it is pasted into. In the probe, the
   caller's next command never ran with the bare form and did run with the subshell. The test accepts either form
   (control C1 below), so the parentheses are a courtesy to the operator's terminal, not a requirement the test enforces.
3. **The reproducer becomes the permanent pin, and it is wider.**
   `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_001_documented_node_check_catches_a_broken_later_file`
   loses its strict xfail, as the repair plan's recipe step 1 directs. It changes in four ways:
   - **Exit status is the verdict.** The old criterion was "exits non-zero *or* names the broken file", which an
     echo loop passes. The test now requires a non-zero exit, plus the broken file's name in node's own output.
   - **Two trees.** The broken file sits in the middle (so first-only and last-only both fail), and a clean tree
     must exit 0 (a line that always fails is no gate either).
   - **A glob population.** It reads CLAUDE.md, REPO-INVENTORY.md and every agent and skill document two levels
     deep. The old list held two documents. Two levels only, because a worktree kept under `.claude/` is a copy.
   - **A floor of six carrier documents**, each of which must still yield a readable gate command. Without it, a
     deleted gate line passes vacuously.

   A code span carrying arguments in those documents is read as a command and run. So an anti-example is written
   in prose: full-gate's old "`node --check src/.../static/*.js` checks only the first" span was reworded for
   this reason.

## QC-3: what the plan assumed, and what fell

| # | Assumption | Check | Result |
| --- | --- | --- | --- |
| A1 | node checks only its first script | probe, broken file first vs. in the middle | SURVIVED (exit 1 vs. 0) |
| A2 | the brief: the glob form also stands in full-gate, steward and possibly qc-checker | read all 17 tracked files that mention node with `--check` | **FELL in part.** The glob was in CLAUDE.md, steward and REPO-INVENTORY. full-gate, qc-checker and ui-change (not in the brief) already looped per file, but ended in an echo, so they exited 0 |
| A3 | a test pins the line's text | grep of `tests/` | **FELL as stated.** Nothing pins the text. One strict-xfail test *runs* the commands, over two documents, with a criterion the echo loops pass |
| A4 | the brief's `… \|\| exit 1; done` loop is the right line | probe, plus pasting it into a shell | SURVIVED as a gate. Its bare `exit 1` kills an interactive shell, hence the subshell |
| A5 | the real tree is clean, so the fix does not turn the gate red | the new loop over all 69 files | SURVIVED (exit 0, 69/69) |
| A6 | a scratch worktree measures its own documents | `schedule_forensics.__file__` with and without `PYTHONPATH` | **FELL.** The module finds the repository through the installed package (`REPO = SRC.parent.parent`), so a worktree reads the main checkout's documents unless `PYTHONPATH=<worktree>/src`. Every run below set it, and the run checked where the package resolved |
| A7 | no version bump, wheel or installers | session-close §6; packaging greps | SURVIVED: no `src/` change, and no packaging reads CLAUDE.md or `.claude/` |
| A8 | ADR-0560 is free | `docs/adr` on `main`, on every open pull request (#738, #746, #747, #748) and on every remote branch | SURVIVED |

## Verification

* **Red first:** `main`'s documents with the new test give `1 failed, 11 xfailed`. The failure names all six
  carriers: CLAUDE.md:189, REPO-INVENTORY.md:474 and steward:98 (glob, exit 0); qc-checker:30, full-gate:56 and
  ui-change:89 (echo loop, exit 0); plus the two prose spans reworded here (REPO-INVENTORY.md:789, full-gate:59).
* **Green:** the fixed tree gives `1 passed, 11 xfailed`. The other eleven U18-family xfails are unchanged.
* **Mutation battery** (whole module each time, in a scratch worktree at `5b907599` with the fix copied in).
  Each mutant below turned the test red by name:
  - M1 CLAUDE.md back to the glob
  - M2 full-gate back to the echo loop
  - M3 steward back to the glob
  - M4 qc-checker back to the echo loop
  - M5 ui-change back to the echo loop
  - M6 REPO-INVENTORY back to the glob
  - M7 CLAUDE.md's gate line deleted
  - M8 a loop that always exits 1
  - M9 a check of only the last file

  Controls stayed green: C1, the bare loop without the subshell, and C2, CLAUDE.md's comment reworded. The
  worktree was restored clean after the battery.
* **The gate:** `ruff check .` 0 (ruff 0.16.9), `ruff format --check .` 0 (1,476 files), `mypy src/` 0 (190
  source files), `bandit -q -r src` exit 0, and the new loop exit 0 over 69 files. Suite and parity:
  full suite (a scratch worktree holding this commit's tree; 29:32): 8,294 passed, 534 skipped, 105 xfailed, 2 failed — the 2 are `tests/reports/test_pdf_export.py`'s `pdfdetach` pair, red identically here on `main`'s own `src/` (this image's `pdfdetach` is a list-only wrapper that refuses to save); the population, 8,935, equals the previous session's, with 3 more environment skips, not identified · `-m parity`: 280 passed, 34 skipped.

## Settled after the first push (was UNVERIFIED)

* **CI's runners have node.** The test needs node and bash, and it skips without them; CI's pytest step
  prints no skip reasons. Settled by the counts: #752's `test (3.11)` on `dee3c6f7` reported 8,225 passed,
  605 skipped, 105 xfailed, against 8,224 / 605 / 106 on both of `main`'s `test` jobs for `5b907599`. One
  test moved from xfailed to passed, and none moved to skipped: the pin runs on CI.

## Deliberately NOT done

* **U18's other findings.** TST-002 (the qc-checker still lints `src/ tests/`), TST-004..007, TST-009 and TST-010
  are untouched and still strict xfails. REPO-INVENTORY.md:474 carries a copy of TST-002's class
  (`ruff check src/ tests/`). That is noted here, not filed.
* **History is not rewritten.** ADRs, SESSION-LOG, HANDOFF-ARCHIVE, the AUDIT-2026-09-23 documents and the repair
  plan keep their "`node --check` clean" lines as records of what was run. Where the glob was the command, those
  lines verified one file. The ledger row A0923-TST-001 stays as session 8 left it; the fix is recorded here.
* **REPO-INVENTORY's "54 vendored JS files"** (69 today) is not restated. The document is stamped 2026-07-18, and
  a volatile figure is better deleted than restated, which is U18's own advice.
* **A "check every file, then fail" loop** (accumulate an exit code, exit at the end) was not adopted. The brief
  and the repair plan name stop-at-first, and node names the failing file itself.

## Consequences

Every gate command a session copies now fails on a broken file anywhere in `static/`, and a test holds every
such command in every instruction document to that. A future skill that prints the gate is checked
automatically. A future edit that deletes the line, or narrows it to one file, is red by name.
