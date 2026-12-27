# Session 6 (2026-12-04, from ~10:30Z) — common facts for every agent. Read FIRST, then the brief you were given.

This OVERRIDES the checkout/paths parts of `docs/STATE/lodestar-2.4-build/wip/notes/session5/PLAN-COMMON.md`
(read that file too: its rulings summary and rules still stand).

- MAIN TREE: /home/user/Schedule-Manipulation-Analysis-Tool-Experiment, branch claude/nice-fermi-vwsjau @ bc5728d4 =
  f592ab0b (stage B: B0, B1, B2, B3, B7 committed and lead-verified) + a merge of `main` @ 676ee840 (#745, the XER
  decoder, ADR-0557, v1.0.309 — no archive member changed; LODESTAR.pyz is current). Draft PR #738. The main tree is
  READ-ONLY to you. Never run a git command that writes anywhere, except where your task explicitly says so.
- YOUR CHECKOUT is the worktree your task names (detached at bc5728d4 unless the task says otherwise). The brief may
  say "YOUR CHECKOUT is the MAIN tree": that is SUPERSEDED — edit only inside your worktree.
- IMPORT TRAP: the editable install resolves `schedule_forensics` to the MAIN tree's src. EVERY python / pytest /
  mypy command you run must be `cd <your worktree> && PYTHONPATH=<your worktree>/src ...`. Prove it once in your notes:
  `PYTHONPATH=<wt>/src python -c "import schedule_forensics as s; print(s.__file__)"` must print a path in <wt>.
- RE-ROOT every path the briefs and probes name under the old container's scratchpad `/tmp/claude-0/s/681654402863/scratchpad/`:
  * `plan/PLAN-COMMON.md`  -> docs/STATE/lodestar-2.4-build/wip/notes/session5/PLAN-COMMON.md (+ this file)
  * `plan/STAGE-B-PLAN.md`, `plan/REVISION.md` -> docs/STATE/lodestar-2.4-build/wip/notes/session5/plan/
  * `maps/M1.md`, `maps/M2.md` -> docs/STATE/lodestar-2.4-build/wip/notes/session5/plan/M1.md, M2.md
  * `maps/m1/`, `maps/m2/` probe scripts -> kept VERBATIM inside docs/STATE/lodestar-2.4-build/wip/notes/session5/probes/maps-m1.md, maps-m2.md
  * `plan/p/…`, `plan/rv/probes/…` probe scripts -> probes/plan-p-probes.md, probes/plan-rv-probes.md; `attack/sk2…` -> probes/attack-sk2.md
  * `build/B<n>.md` of a FINISHED stage (B0 B1 B2 B3 B7) -> docs/STATE/lodestar-2.4-build/wip/notes/session5/B<n>.md
  * YOUR notes: /tmp/claude-0/s/860729141718/scratchpad/build/<id>.md ; your scratch: /tmp/claude-0/s/860729141718/scratchpad/build/<id>/
  A probe you need: extract it from the .md into YOUR scratch dir and run it from there (never write a .py under docs/).
- THE BRIEFS ARE OLDER THAN THE TREE (written before B2/B3/B7 landed and before main was merged): line numbers drift,
  and a premise may have fallen. QC-3: before the first edit, re-check every premise your brief builds on against your
  worktree; a fallen premise goes in your notes and your return — do not build on it.
- RULED by the operator 2026-12-04 ~10:40Z (CONTRACT.md rulings 12-14, verbatim there): G38, G39, G41, G49, G50 —
  "take the defaults" (build exactly the default each flag states); G51 — "(a), leave task 0 out" (the project summary,
  Unique ID 0, is left out by select() under a reason of its own, named on the page only — built by its own stage, G51);
  G35's duration extras — "keep 2 decimals" (no veto). No flag of stage B is open any more.
- TRIPWIRE: tests/reports/test_record_2_2.py is in your gate. If it goes red, an Excel list's world moved: STOP and say so.
- The LEAD rebuilds the archive (`tools/lodestar/build_lodestar.py`). You never run the builder against the main tree.
  If you edited an archive member, say "REBUILD NEEDED" and name the lockstep tests left red (expected). You MAY run the
  builder inside YOUR worktree to see whether the rest of your gate is green with a fresh archive, but then report it.
- Gate for your stage, in your worktree: your named test files + the tripwire + the files your brief names (named files
  only, ONE pytest process at a time — three agents share 4 CPUs), then the WHOLE-tree `ruff check .` and
  `ruff format --check .`, `python -m mypy src/` and `bandit -q -r src` (only a non-zero exit fails). Red before green
  (keep the command + summary line), mutants in a scratch COPY (never in your worktree), an archive member you touched
  run under Python 3.10 with a std-lib probe: /root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10
- Never create or leave a `.py` file anywhere under docs/ (CI lints the whole tree).
- A weekly rate limit killed six agents mid-stage on 2026-12-04: write your notes to disk AS YOU GO (what is done, what
  is red/green, what remains) so a successor can resume from them instead of restarting.
- RETURN COMPACTLY (the shape and word cap your brief names, else under 250 words). Detail goes in your notes file.
