# Common to every brief of session 18 (lead A184, Opus 5.5) — part of your brief: read it WHOLE, then `$B/briefs/_COMMON-S17.md` and `$B/briefs/_COMMON-S16.md` WHOLE

S = `/tmp/claude-0/s/670510468272/scratchpad`, B = `$S/build`. The old paths `/tmp/claude-0/s/563901153162/scratchpad`,
`/tmp/claude-0/s/194192913051/scratchpad` and `/tmp/claude-0/s/802787920585/scratchpad` are SYMLINKS to THIS S: a path inside an
older note resolves to this tree.

THIS WINS over `_COMMON-S17.md` and `_COMMON-S16.md` where they differ:
- READ FIRST, WHOLE: `$B/STAGE-RULES.md` · `$B/notes/LEAD-RULINGS-A181.md` · `$B/notes/LEAD-RULINGS-A182.md` ·
  `$B/notes/LEAD-RULINGS-A183.md` · `$B/notes/LEAD-RULINGS-A184.md` (the NEWEST wins; all win over every design, brief and note).
- A NEW CONTAINER AGAIN (2026-12-12). SURVIVED (committed on #738, copied into `$B` by the lead): the rulings, every agent's notes
  and RETURN files (`$B/notes/`), the designs (`$B/lanep/`, `$B/dd/`, `$B/splits/`, `$B/hot/`), the lane briefs (`$B/lanes/`),
  the patches (`$B/wip/`). GONE: EVERY earlier agent's scratch (`scratch/…`, `lanep/probes/…`, `hot/probes/…`, dialog drivers,
  mutant copies, logs) and the operator's own file. Re-create a probe or a mutant from its DESCRIPTION and SAY so, or write
  "NOT RE-RUN: cannot be re-created". Nothing under `$B/scratch/` outlives this container unless the lead commits it: every number
  that matters goes in your NOTES with the command that printed it.
- EVERY agent is Opus 5.5 (Fable is spent until 2026-12-17 05:00Z): say so in your notes' header.
- THE MACHINE (set up and smoke-tested by the lead at 14:55Z): Python 3.13.18 with the project's deps and Playwright 1.63.0
  (`chrome_kwargs()` -> chromium-headless-shell 158.0.8127.88); Python 3.10.20 at
  `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`; Java 21; poppler (`pdftotext`, `pdftoppm`);
  `xvfb-run`. THE FULL CHROMIUM (headed, for the REAL print dialog — ONLY where your brief allows it):
  `/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` (Chrome for Testing 158.0.8127.88), under
  `xvfb-run -a -s "-screen 0 1500x1000x24"`, flags `--no-sandbox --disable-background-networking --disable-component-update
  --no-first-run` (R-98), a FRESH profile per run under `$B/scratch/<id>/`. NEVER pip install anything.
- THE IMPORT TRAP is real here too (the lead's checkout has the package installed editable from MAIN's tree): every python /
  pytest / mypy is `cd T && PYTHONPATH=T/src:T/tests python …`; prove it once in your notes
  (`python -c "import schedule_forensics as s; print(s.__file__)"` prints a path under T).
- The repo checkout `/home/user/Schedule-Manipulation-Analysis-Tool-Experiment` is the LEAD's: never read code from it (it is
  MAIN's tree, not #738's), never build in it. Your T is the worktree your launch message names.
- TWO chains run at once on this machine's four cores: a browser timeout is re-run ALONE once before it is called a finding.
- `gh` works for READS of `polittdj/Schedule-Manipulation-Analysis-Tool-Experiment`. NEVER write to GitHub; never git add /
  commit / push / stash / checkout / reset / rebase in any worktree (the lead does).
- A DESIGN / ATTACK / FOLD agent edits NO tracked file in T: prototypes live in a COPY (`cp -r T $B/scratch/<id>/proto`), and a
  prototype's diff is saved as a patch file under `$B/<lane folder>/` with the commit it applies to.
- Your structured return is TERSE (it lands in the lead's context). The detail lives in `$B/notes/<id>.md` and the documents your
  brief names. Take every time you write from `date -u`.
