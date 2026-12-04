# Handoff — 2026-12-04 (c) (the documented `node --check` gate fails on any broken file — one file per call, and the loop's exit status is the verdict: A0923-TST-001 of repair unit U18 · ADR-0560 · v1.0.312)

> **Repair unit U18, finding TST-001 only**, at the operator's brief of 2026-12-04. Branch `claude/serene-lamport-pkqsnp`,
> from `main` @ `5b907599`, draft pull request, handed by the operator (15:10Z, in this session) to session A172 to merge — the merge coordinator they named on 2026-12-04. Documents, `.claude/` and one test only: no `src/`
> change, so no version bump, wheel or installers of its own — it carries `main`'s **v1.0.312** (#746's). ADR-0560 was free on `main`, on #738 / #746 /
> #747 / #748 (they hold 0555, 0556, 0558) and on every remote branch when it was numbered (13:10Z); #751, opened at
> 13:44Z, also holds ADR-0560 — whichever of the two merges later renumbers, and A172 decides.

**Recorded first — pull request #749's merge (owed by this work commit, observed through the API).** #749 (ADR-0559,
v1.0.311) was squash-merged by the operator at 2026-12-04 12:47:31Z as `5b907599` (parent `676ee840`), 81 seconds after
its head `68715973`'s 11 checks completed green (12:46:10Z); squash tree `755f9226` is identical to the head's; the squash
message carries no model name. `main`'s installer-smoke #883 (47337543715) for `5b907599`: success; `main`'s CI #2118
(47337543717): success — both `test` jobs 8,224 passed, 605 skipped, 106 xfailed.

**Also recorded — #747's merge (observed through the API after this branch's first push).** #747 (the record of #744
corrected; documents only, ADR-0555 amended, no version change) was squash-merged at 2026-12-04 15:43:32Z as `a4ac3e56`
(parent `5b907599`), 39 seconds after its head `fd5d0882`'s 9 checks completed green (15:42:53Z); squash tree `730340b6`
is identical to the head's; unlike the squash messages recorded before it, its co-author trailer names a model.
`main`'s CI #2131 (47367985243) for `a4ac3e56`: success. This
branch merged `a4ac3e56` after its own head `7d0f500f` went green (9/9; both `test` jobs 8,225 passed, 605 skipped,
105 xfailed): the only conflicts were SESSION-LOG's and LESSONS-LEARNED's new entries, and both entries were kept.

**And #746's merge (observed through the API).** #746 (ADR-0556, the product's Java lookup; v1.0.312, the nine
installers rebuilt) was squash-merged at 2026-12-04 17:38:05Z as `34fdf5a4` (parent `a4ac3e56`), 45 seconds after its
head `748d5cbd`'s 11 checks completed green (17:37:20Z); squash tree `3ecd3b9c` is identical to the head's; its co-author
trailer names a model. `main`'s installer-smoke #891 (47389112603) for `34fdf5a4`: **failure** — its `linux` job exited 22
on a `curl` that got HTTP 500, on a tree identical to the head whose own `linux` check was green; not diagnosed here
(POLARIS work is winding down and A172 coordinates). `main`'s CI #2136 (47389113724): IN PROGRESS at 17:55Z. This branch
merged `34fdf5a4`: #746's handoff section is archived under this one, and the logs, the lessons and the kickoff's closing
line keep both sides.

**What was wrong (measured, node v22.23.5, a throwaway tree `a_ok.js` / broken `m_bad.js` / `z_ok.js`).** The glob in
CLAUDE.md:189, steward SKILL.md:98 and REPO-INVENTORY.md:474 hands node several files; node checks the FIRST and passes
the rest to it as arguments — exit 0, the broken file never named. full-gate SKILL.md:56, qc-checker.md:30 and ui-change
SKILL.md:89 already looped per file but ended `|| echo "JS FAIL: $f"` — the file named, exit 0 (broken file in the middle
or last). On the real tree the glob checked only `a11y.js` of 69; per file, 69 of 69 pass — no syntax error was hiding,
but every earlier "`node --check` exit 0" after a glob run verified one file.

**What landed (ADR-0560).** One gate line wherever a session takes the gate:
`(for f in src/schedule_forensics/web/static/*.js; do node --check "$f" || exit 1; done)` — the subshell because a bare
`exit 1` closes the terminal it is pasted into (measured). `test_a0923_tst_001_documented_node_check_catches_a_broken_later_file`
lost its strict xfail and now holds every instruction document (CLAUDE.md, REPO-INVENTORY, every agent/skill `.md` two
levels deep, by glob): exit non-zero AND name the broken file (middle of three), exit 0 on a clean tree, and six carrier
documents must each still yield a gate command.

**Verified.** Red first: `main`'s documents + the new test → `1 failed, 11 xfailed`, all six carriers named. Green: `1
passed, 11 xfailed`. Mutants (whole module, scratch worktree): 9 of 9 red by name (each carrier reverted, the CLAUDE.md
line deleted, an always-failing loop, a last-file-only check); controls C1 (bare loop, no subshell) and C2 (comment
reworded) green. Gate: `ruff check .` 0 (ruff 0.16.9) · `ruff format --check .` 0 (1,476 files) · `mypy src/` 0 (190
source files) · `bandit -q -r src` exit 0 · the new loop exit 0 over 69 files · full suite (a scratch worktree holding this commit's tree; 29:32): 8,294 passed, 534 skipped, 105 xfailed, 2 failed — the 2 are `tests/reports/test_pdf_export.py`'s `pdfdetach` pair, red identically here on `main`'s own `src/` (this image's `pdfdetach` is a list-only wrapper that refuses to save); the population, 8,935, equals the previous session's, with 3 more environment skips, not identified · `-m parity`: 280 passed, 34 skipped.

**Settled after the first push (was UNVERIFIED):** CI's runners have node: #752's `test (3.11)` on `dee3c6f7` reported 8,225 passed, 605 skipped, 105 xfailed, against `main`'s 8,224 / 605 / 106 for `5b907599` — the pin runs and passes on CI.

**Not fixed here:** U18's other findings (TST-002, 004–007, 009, 010 — still strict xfails); REPO-INVENTORY.md:474 still
reads `ruff check src/ tests/` (TST-002's class). **Still open from the 2026-12-04 (b) section (now archived):** the
operator's four XER rulings and the five found-not-fixed figure defects ADR-0559 lists.

**Traps this session paid for, by name.**
* **A gate step is judged by its exit status, not its printout** — a per-file loop ending `|| echo` names the broken file
  and exits 0; the old reproducer's "exits non-zero OR names the file" criterion would have passed it.
* **The audit modules find the repository through the installed package** (`REPO = SRC.parent.parent`): a scratch worktree
  measures its own documents only with `PYTHONPATH=<worktree>/src` — print `schedule_forensics.__file__` before a battery.
* **A code span carrying arguments in an instruction document is now RUN by the TST-001 pin** — write anti-examples in prose.
* **This container had no project install** (no fastapi, no bandit): `python -m pip install -e ".[dev]"` before any gate.

**Next.** A172 merges this in its queue order, or not. Whichever of this and #748 / #751 merges later merges `main` and rewrites
its state documents on top; #751 also holds ADR-0560, so whichever of the two merges later renumbers it. Then U18's remaining findings, or the campaign's queue as the archived
2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md` hold it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
