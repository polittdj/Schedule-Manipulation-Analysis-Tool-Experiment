# Landing the stress fixes S2 to S11: the hand-over of 2026-12-27

Written at 16:15 UTC on 2026-12-27 by the session that built them. It lies on the branch of the last item, `claude/stress-s11-small-false-verdicts`, so that writing it restarts no checks on an open pull request. `main`'s `docs/STATE/HANDOFF.md` is the live truth for `main`; this file is for the ten pull requests.

## Where things stand

| Item | ADR | Version | Branch | State |
|---|---|---|---|---|
| S1 | 0586 | 1.0.330 | merged | **#773**, squash-merged as `97035daa`; tree equal to its green head `812bc693` (27 of 27) |
| S2 | 0587 | 1.0.331 | `claude/stress-s2-tcpi-overspent` | **#774, open draft**, head `49a282df`, complete with documents and installers. At 16:02 UTC 13 checks green, 11 running, none red |
| S3 | 0588 | 1.0.332 | `claude/stress-s3-spi-t-baselined-only` | code, tests, ADR; no pull request yet |
| S4 | 0589 | 1.0.333 | `claude/stress-s4-margin-left` | the same (changes the solver: an override of 0) |
| S5 | 0590 | 1.0.334 | `claude/stress-s5-due-by-the-data-date` | the same |
| S6 | 0591 | 1.0.335 | `claude/stress-s6-broken-down-not-deleted` | the same |
| S7 | 0592 | 1.0.336 | `claude/stress-s7-calendar-working-time` | the same |
| S8 | 0593 | 1.0.337 | `claude/stress-s8-dates-and-progress-taken-back` | the same; holds S6 |
| S9 | 0595 | 1.0.338 | `claude/stress-s9-calendars-leveling-budget` | the same; holds S7 and S8 |
| S10 | 0594 | 1.0.339 | `claude/stress-s10-redundant-links` | the same |
| S11 | 0596 | 1.0.340 | `claude/stress-s11-small-false-verdicts` | the same; holds S5, S9 and S10 |

Land them in this order, one at a time. Each rewrites the same state documents and installers, so two open at once cost a second run of the checks.

**The operator's word** (David Politte, 2026-12-27, to this session): asked "Can I squash-merge #773 now, and then the S2 to S11 pull requests into `main` one at a time, each only after its checks are green and its tester's findings are fixed or written down?", he answered "Yes.  You Can squash and merge what you need". A new session acts on it only if he says so there too; the prompt he was given does.

## One round, for item N

1. **Merge the item before it**, once all 27 checks are green on its present head: in that item's worktree, `python $L/merge.py <N-1> <pull request>`. It refuses if a check is not green, if `main` moved, if anybody commented, or if the head is not the worktree's own commit. It prints whether the trees are equal.
2. **Land N**: in its worktree, `python $L/land.py <N>`. It takes in `main`, rotates the handoff, adds the log, the lesson, the kickoff card and the README mark, brings the rounding ledger and the audit report's census up to date, regenerates the metric dictionary, sets the version and rebuilds the wheel and nine installers. It stops at a conflict in code.
3. **Read what it wrote** (`git diff --cached -- docs/STATE/HANDOFF.md docs/STATE/SESSION-LOG.md`), then `$L/gate.sh <N>`. All lanes must be green.
4. **Ship**: `python $L/ship.py <N>` commits, pushes and opens the draft pull request. Subscribe to it. Checks take 60 to 75 minutes; the browser job alone took 57 to 74, not the 25 of the steward skill.

Set-up in a fresh container:

```bash
cd <the repository>; git fetch --unshallow origin 2>/dev/null; git fetch origin
pip install -e ".[dev,browser]" build
L=<your scratchpad>/landing; mkdir -p $L
for f in $(git ls-tree --name-only origin/claude/stress-s11-small-false-verdicts docs/STATE/stress-2026-12-27/landing/ | grep '\.txt$'); do git show origin/claude/stress-s11-small-false-verdicts:$f > $L/$(basename ${f%.txt}); done
chmod +x $L/gate.sh
# your own two commit lines, and your own pull request footer:
$EDITOR $L/trailer.txt $L/footer.txt
# one worktree per item, on its remote branch:
git worktree add -B local/s3 <your scratchpad>/wt-s3 origin/claude/stress-s3-spi-t-baselined-only
```

At S11 this folder goes into `main` with the rest, as the record of how it was done.

## How they were checked

- Every item was red on `main` first. Three rounds of independent testers attacked them; each ADR has what fell.
- All eleven together, on the final code: 6,392 tests green in three lanes (engine, AI, model, importers, audit; every page test that needs no browser; the guards). Reports, installers, parity: 5,112 green on the version before the last three small fixes.
- **Not checked:** those last fixes (S6's heading rows, S7 and S9's unfinished work behind the data date, S8's milestones) were tried with the tester's own scripts, but no fresh tester has seen them. The browser tests run only in CI. No real Primavera file was at hand.

## How the landing went on (the session of 2026-12-27, 20:17 UTC)

S2 to S10 are #774 to #782, merged; S11 is the pull request that brings this folder into `main`. The table at the top is of the day it was written. What changed in the tools and why:

- **`land.py` merges the branch of the item before, not `main`,** when that branch's tree is `main`'s tree. After a squash git no longer knows that S9 holds S8, and the same code on both sides conflicts (S9 did, in `diff.py` and `manipulation.py`). `main` is then recorded as merged with `-s ours`, which drops nothing because the two trees are the same.
- **`tests/engine/test_manipulation.py`** gets a block from S6, S7, S8, S9 and S11. Each branch took the one before it in; the script takes the branch's version only if no definition of `main`'s is missing from it.
- S5 to S11 were landed one after another against a copy of the repository before S5 was, and nothing was left to do by hand.
- **`land_old.py`, `old_data.py` and `gate_old.sh`** are the same for the five pull requests of 2026-12-04 (#752, #750, #748, #751, #753), which the operator asked to have resolved: "Whatever it is do it as long as it makes sense." They land after S11, in that order.
- **S6's last fix was attacked** and fell (ADR-0591, "the last by the session that landed this").

## Traps this session paid for

- **Run `tests/guards` before every first push.** #773 went red once over five new `round()` calls that were not in `tests/guards/round_site_ledger.tsv`. `gate.sh` runs the folder, `land.py` writes the ledger.
- **A macOS check that ends "cancelled" with no steps never got a machine.** It happened on #773 and on `main`'s run for `97035daa` (where `check` was then skipped). The same tree had passed on macOS under #773. One re-run of the failed jobs is allowed, once the run is over.
- **Two PDF tests fail in this container on `main` too** (`tests/reports/test_pdf_export.py`, the two that call `pdfdetach`): the image has a restricted `pdfdetach`.
- **Never merge into a tree that a suite is running on.** One full run was thrown away for it.
- **New page-module functions must be re-exported by `web/app.py`** (`tests/web/test_monolith_split_contract.py`).
- S8 closes A0923-CPM-015 too. Its marker is off and its row marked on that branch; the marker is strict, so it must stay off.

## Open after S11

1. **POLARIS as separate modules,** then **the One-Pager / LODESTAR swap.** Plan mode first for both. The archive's section of 2026-12-27 (b) describes them.
2. **Found on the way, not fixed:** the solver finds the children of a summary by WBS only (`engine/summary_logic.py`), so on a file whose WBS column does not follow the outline a link on a summary moves nothing. No file of the operator's that was checked has links on a summary. A pull request of its own.
3. **Also recorded, in the ADRs' last sections:** a lead in elapsed days is stored by the importer as working time (0596); the risk engine takes the whole duration of a started activity without a remaining (0589).
4. The other open pull requests (#748, #750 to #753) are not this session's. They were not touched.
