# Brief — independent review of the HOTFIX pull request (adversarial; you did not build it)

Read `$B/COMMON-S7.md` first (B=/tmp/claude-0/s/145695053445/scratchpad/build). Your id: `hotfix-verify`. Notes:
`$B/notes/hotfix-verify.md`. You change NOTHING in any worktree and push nothing; you judge.

The claim under review: branch `claude/hotfix-fastapi-otel-bound` (draft PR against `main`; the builder's notes
`$B/notes/hotfix.md`, its brief `$B/briefs/hotfix.md`) bounds `fastapi<0.142` so that a fresh install of the product
serves requests again and carries no `opentelemetry-api`, at v1.0.313 with ADR-0563, the wheel and nine installers
rebuilt, and documents that are TRUE. The merge coordinator merges on your verdict plus CI. A wrong MERGE is worse
than a slow one; a false BLOCK costs 90 minutes of CI. Your job is to REFUTE, with executed evidence.

Your checkout: `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment fetch origin
claude/hotfix-fastapi-otel-bound` then `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment worktree
add --detach $B/wt/hotfix-verify FETCH_HEAD` (if it exists already, a predecessor died: read your notes file and
resume). Scratch: `$B/scratch/hotfix-verify/`. Build your OWN environments there; trust none of the builder's.

Attack, at least:
1. Fresh machines. For Python 3.11, 3.13 and 3.14 (`uv python install`; CI's installer-smoke used 3.14.4): a clean
   venv, install the BUILT WHEEL the branch carries (find where the installers take it from; if the wheel is only
   embedded in an installer, extract it) — not an editable install. Then: `pip list` (fastapi < 0.142? any
   `opentelemetry*`?), `$B/notes/probe500.py`-style requests against the real app (200s, no 500), and
   `pip check`. Also one editable install as CI's `test` job does (`pip install -e '.[dev]'`).
2. The pristine side: the same on `origin/main` `34fdf5a4` must still be RED today (if it is not, the premise
   moved — say so loudly: someone may have yanked or fixed a release).
3. The bound is the right one: which fastapi release first requires opentelemetry-api (read METADATA of the
   releases around it)? Is `<0.142` the tightest true bound, and does the comment in `pyproject.toml` say only what
   was measured?
4. Teeth: in a scratch COPY, revert the bound -> the new tests go red BY NAME; neuter the closure guard's walk ->
   something goes red; plant a forbidden distribution reachable from a declared dependency (a fake dist-info is
   enough) -> red with the chain printed; plant an UNREACHABLE one -> still green. Run the new tests in the red
   environment: red.
5. Collateral: `pip-audit` on the fresh closure; the `floor` job's world (`constraints/floor.txt`) and the
   known-good dry-run (`pip install --dry-run -e '.[dev]' -c constraints/known-good.txt`) still resolve; every
   place that states the fastapi range or the runtime closure agrees (grep the whole tree, not the diff).
6. The installers: all nine carry the SAME wheel as `dist`/the source tree would build now (the lockstep tests), its
   METADATA shows the new bound, the version is 1.0.313 everywhere the repo pins it.
7. The documents, sentence by sentence (ADR-0563, HANDOFF.md, HANDOFF-ARCHIVE.md's new top section, SESSION-LOG.md,
   LESSONS-LEARNED.md, NEXT-SESSION-PROMPT.md, the PR description through the REST API): every SHA, time, count,
   version and name re-derived from the tree, `git`, PyPI or the API; no `@@` marker; no promise of a follow-up;
   nothing claimed that was not run; `tests/test_state_docs.py` and `tests/test_standing_rules.py` green.
8. Scope: `git diff --stat origin/main...HEAD` — every changed file is this hotfix's; nothing of LODESTAR 2.5 or of
   another open PR; the CUI guard passes over the diff (`tools/ci_cui_guard.sh` — read how CI calls it).
9. Whatever else you think of. Count the class beside the case: are there OTHER declared ranges whose newest
   release pulls a forbidden distribution today (walk the closure for each declared dependency unbounded)?

Verdict: `MERGE`, `MERGE-WITH-NOTES` (true and safe; notes can ride later) or `BLOCK` (a defect that makes the fix
false, unsafe, or a document untrue). Each defect: id, severity (`blocking` | `note`), the claim, the executed
evidence (command + output line), a proposed fix. Return under 400 words; detail in your notes.
