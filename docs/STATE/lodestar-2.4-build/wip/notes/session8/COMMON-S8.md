# Session 8 (A174, 2026-12-05 from 01:15Z) — common facts for every agent. Read FIRST, then your brief.

- THE REPO: /home/user/Schedule-Manipulation-Analysis-Tool-Experiment (the MAIN tree; branch claude/nice-fermi-vwsjau,
  draft PR #738 = LODESTAR 2.5.0). The main tree is READ-ONLY to you unless your brief says otherwise. `CLAUDE.md`'s two
  laws and QC-1 / QC-2 / QC-3 bind you (you were given CLAUDE.md; do not re-read it).
- BUILD DIR  B=/tmp/claude-0/s/422178489013/scratchpad/build
  * your notes:    $B/notes/<your id>.md   — written AS YOU GO (done / red-green pairs with commands / in progress /
    exact next step / UNVERIFIED). A rate limit or a restart can kill you mid-stage: a successor resumes from this file.
  * your scratch:  $B/scratch/<your id>/   (mutant copies, probes, venvs). Never write a `.py` anywhere under `docs/`.
  * your worktree: the one your brief names. Edit ONLY there. Never two agents in one tree.
- IMPORT TRAP: the system Python's editable install resolves `schedule_forensics` to the MAIN tree's `src`. In a worktree
  EVERY python / pytest / mypy command is `cd <wt> || exit 1; PYTHONPATH=<wt>/src python ...` (`python -I` ignores
  PYTHONPATH: never use `-I` for this). Prove it once in your notes:
  `PYTHONPATH=<wt>/src python -c "import schedule_forensics as s; print(s.__file__)"` prints a path inside <wt>.
  A subagent's shell STARTS IN THE MAIN TREE and the cwd is reset between commands: begin every command with
  `cd <wt> || exit 1`. Invoke a copy's tools by absolute path.
- THE SYSTEM PYTHON was re-installed by the lead at 01:20Z (`pip install -e '.[dev,browser]'`, after the hotfix #754 was
  merged into this branch): fastapi 0.141.1, playwright 1.65.3, pytest 9.1.1. Do not `pip install` into the system Python.
- CPU: 4 cores shared by every agent. ONE heavy process at a time per agent (one pytest OR one mutation run OR one
  browser). Targeted pytest only (named files): `python -u -m pytest <files> -q -p no:cacheprovider`. Never the whole
  suite unless your brief says so. Read the summary line before you report it; a piped exit code is the pipe's.
- Tools here: Python 3.13 (default), a real 3.10 at /root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10
  (`uv python install <ver>` adds others), Java 21, node 22, LibreOffice (check `soffice --version`), Chromium for
  playwright through `tests/web/browser_chrome.chrome_kwargs()`. Listen on no port 8797-8813 and not on 47931.
- Environment-only reds (red on the pristine tree too; name them, do not chase them): the two `pdfdetach` tests in
  `tests/reports/test_pdf_export.py`; `tests/web/test_onepager_caption_browser.py::test_the_data_date_captions_box_clears_the_last_band_on_both_pages[3]` / `[40]`.
- GIT: never `git add` / `commit` / `push` / `stash` / `checkout` / `reset` / `rebase` unless your brief gives it to you.
  Never rebase, never force-push, never amend a pushed commit — merge commits only.
- TIME: read `date -u` before you write a time. Never estimate one.
- Red before green: every test you add or re-pin is SEEN to fail in the state where its claim is false (keep the
  command and its summary line). Mutants run in a scratch COPY, never in your worktree. An oracle is independent of
  what it judges. A pin moves by name, for a stated reason. Never skip, delete or loosen a test to get green.
- Say what you did not verify: UNVERIFIED goes in your notes and your return, never silence.
- RETURN COMPACTLY (the shape your brief names). Detail lives in your notes file.
- (A174) SESSION 7's BUILD DIR IS GONE (`/tmp/claude-0/s/145695053445/…` died with its container). Where the plan, a map or a
  plan brief names `$B/plan/…`, `$B/maps/…`, `$B/notes/…` or `$B/wt/Cmaps`, read the branch's copy instead:
  `docs/STATE/lodestar-2.4-build/wip/notes/session7/{plan,maps,…}` (in your worktree or the main tree: the same bytes), and
  `docs/STATE/lodestar-2.4-build/CONTRACT.md` for the contract. `$B/scripts/agent_tail.py` does not exist either.
- (A174) THE OPERATOR'S WEEKLY ALLOWANCE IS NEARLY SPENT. Work in a straight line: read what your brief names and no more,
  build, prove, return. Write your notes file EARLY and after every finished item — if a limit stops you mid-stage, a
  successor resumes from it and nothing is paid for twice. No extra exploration, no extra renders, no extra mutants.
- (A174, WAVE 1, from 05:05Z) STAGE C's CORE IS IN THE MAIN TREE: commit `ced1bfd1` (what it built, left out and did not
  verify: `docs/STATE/lodestar-2.4-build/wip/notes/session8/Ccore.md`; the lead's own checks: `S8-lead.md` beside it). The main
  tree's head is `89e70076` (= `ced1bfd1` + documents + one test-patience fix); its parent before C-core is `7d8b0170`. The
  worktree `$B/wt/Ccore` is GONE. The main tree is READ-ONLY to every agent of this wave: take what you need with
  `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment archive <commit> src tests tools pyproject.toml lodestar | tar -x -C <your scratch>/<name>`
  and run there with `PYTHONPATH=<that copy>/src` (prove the import once). Nobody commits; nobody edits the main tree.
- (A174) You run on a model that is NOT the lead's. The lead re-runs every claim before it is used: give each finding
  its exact command and the line it printed. A claim with no executed evidence is dropped. Say UNVERIFIED where you did not run.
