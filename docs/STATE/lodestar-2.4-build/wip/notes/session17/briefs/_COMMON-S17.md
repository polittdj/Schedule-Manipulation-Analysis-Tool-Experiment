# Common to every brief of session 17 (lead A183, Opus 5.5) — part of your brief: read it WHOLE, then `$B/briefs/_COMMON-S16.md` WHOLE

S = `/tmp/claude-0/s/802787920585/scratchpad`, B = `$S/build`. Where `_COMMON-S16.md` names `/tmp/claude-0/s/194192913051/scratchpad`
(or `563901153162`) that path is a SYMLINK to THIS S: the same rules, this container.

THIS WINS over `_COMMON-S16.md` where they differ:
- READ FIRST: `$B/STAGE-RULES.md` (whole) · `$B/notes/LEAD-RULINGS-A181.md` (whole) · `$B/notes/LEAD-RULINGS-A182.md` (whole) ·
  `$B/notes/LEAD-RULINGS-A183.md` (whole; the NEWEST wins) · then your brief and what it names.
- A NEW CONTAINER AGAIN (session 16's died ~15:35Z). SURVIVED (committed, copied into `$B`): the rulings, every agent's notes and
  RETURN (`$B/notes/`), the hotfix designs (`$B/hot/`), the lane briefs (`$B/lanes/`), the hotfix patches (`$B/wip/`). GONE:
  every earlier agent's scratch (`scratch/…`, `hot/probes/…`) and the operator's own file. Re-create a probe or mutant from its
  description and SAY so, or say "NOT RE-RUN: cannot be re-created". Nothing you write under `$B/scratch/` outlives this container
  unless the lead commits it: put every number that matters in your NOTES.
- EVERY agent this session is Opus 5.5 (Fable is spent until 2026-12-17 05:00Z). Say it in your notes' header.
- `gh` works for READS of `polittdj/Schedule-Manipulation-Analysis-Tool-Experiment` (e.g. a blob at an old commit:
  `gh api 'repos/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/contents/<path>?ref=<sha>' -H 'Accept: application/vnd.github.raw' > file`).
  NEVER write to GitHub (no push, no comment, no PR action): the lead does.
- The repo checkout `/home/user/schedule-manipulation-analysis-tool-experiment` is the lead's (shallow). Never build in it; your T
  is a worktree under `$B/wt/` or a copy under `$B/scratch/<id>/`.
- Two workflows share this machine's four cores: a browser timeout is re-run ALONE once before it is called a finding.
- Python 3.10: `/root/.local/share/uv/python/cpython-3.10.20-linux-x86_64-gnu/bin/python3.10` (or `uv python find 3.10`).
- Your structured return is TERSE (it lands in the lead's context). Detail goes in `$B/notes/<id>.md`.
