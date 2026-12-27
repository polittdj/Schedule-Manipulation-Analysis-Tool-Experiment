# Common to every BUILD / VERIFY brief of session 16 (LODESTAR 2.5.0 and the POLARIS hotfix, lead A182) — part of your brief: read it WHOLE

S = `/tmp/claude-0/s/194192913051/scratchpad`. B = `/tmp/claude-0/s/194192913051/scratchpad/build`. Your id and your checkout come in your
launch message; call the checkout T.
READ FIRST, in this order: `$B/STAGE-RULES.md` (whole) · `$B/notes/LEAD-RULINGS-A181.md` (whole: R-74 … R-100) · then
`$B/notes/LEAD-RULINGS-A182.md` (whole: R-101 on; the NEWER file WINS, and both WIN over every design, map and brief) · what your
brief names. Every design, map, note and RETURN is TESTIMONY: the tree is the truth; find every anchor BY NAME (grep), never by a
line number in a note.

- THIS IS A NEW CONTAINER (session 15's died 2026-12-10 ~21:20Z). What SURVIVED: every lane's tree (re-made by the lead from
  `session15/wip/*.patch`), every agent's notes and RETURN files (`$B/notes/`), the designs (`$B/splits/`, `$B/dd/`, `$B/lanep/`),
  the work-list (`$B/worklist/`). What is GONE — never claim to have read or re-run it: every earlier agent's SCRATCH
  (`scratch/<id>/`: probes, mutant copies, logs — a note that cites `scratch/...` or `lanep/probes/...` cites a file that no longer
  exists; rebuild a probe or a mutant from its DESCRIPTION in the notes / JSON, and say "re-created from its description" or
  "NOT RE-RUN: cannot be re-created"), and THE OPERATOR'S OWN FILE (`scratch/operator/`: their .mpp, its XML, the screenshot).
  Anything that needed the operator's file is UNVERIFIED in this session unless the lead's rulings file says it is back.
  The old path `/tmp/claude-0/s/563901153162/scratchpad` is a symlink to S, so an old path inside a note resolves to the NEW tree.
- CHECKOUT: T is a worktree the LEAD made. A BUILDER / FIXER edits ONLY the files its brief says it OWNS, only in T. A VERIFIER
  edits no tracked file anywhere. Nobody runs `git add / commit / push / stash / checkout / reset / rebase`: the lead commits.
  (`git diff`, `git status`, `git show` are fine. The lane's files are STAGED in T's index: `git -C T diff --cached` shows the
  predecessors' work, `git -C T diff` shows what was edited since; `git -C T diff HEAD` shows both.)
- IMPORT TRAP: every python / pytest / mypy is `cd T || exit 1; PYTHONPATH=T/src:T/tests python …`; prove it once in your notes
  (`python -c "import schedule_forensics as s; print(s.__file__)"` prints a path under T).
- ONE python / java / browser process at a time; named test files only, never a directory:
  `python -u -m pytest <files> -q -p no:cacheprovider`; read the summary line; a piped exit code is the pipe's. NO tool call
  blocks more than about 4 minutes: longer runs go to the background with output under `$B/scratch/<id>/` and are polled.
  THREE other agents share this machine's four cores: a browser timeout is re-run ALONE once before it is called a finding.
- NEVER pip install; Playwright is pinned at 1.63.0; a browser only through `tests/web/browser_chrome.chrome_kwargs()` (unless
  your brief allows the FULL Chromium by name); no port 8797-8813, not 47931. Python 3.10 (the archive's floor):
  `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`. Java 21, LibreOffice, poppler are here.
- QC-3 FIRST, before any edit: write down the assumptions your part rests on; attack each with an executed check on the unchanged
  checkout; record what fell. A premise that falls changes your build: say so; if it changes a file you do not own, or a ruling,
  STOP and return `lead_ruling_needed`.
- RED BEFORE GREEN: every test you add or re-pin is SEEN failing in the state where its claim is false (command + summary line in
  your notes). An oracle is independent of what it judges: never a value the code under test printed. Mutants only in a COPY
  (`cp -r T $B/scratch/<id>/m1`), each red BY NAME. Never delete, skip or loosen a test; a pin moves by name, for a stated reason,
  and is listed in your return (ANTI-WEAKENING: no existing assert changed without the lead's note).
- STOP, NOT RECORD: if you would change behaviour beyond your brief, return STOP and name the change. A finding for the lead is a
  STOP for the lead's ruling, never a note.
- LAW 2: a number or a drawn span equals its oracle, or is refused BY NAME — never a guess, never 0 for "unknown".
  LAW 1: no schedule content in a log or an error message; nothing new on disk; no network. NO `assert` in `src/`; std-lib only and
  Python 3.10 syntax in every module the archive carries (`tools/lodestar/build_lodestar.py` MODULES) — run a std-lib probe of what
  you changed under 3.10.
- THE GATE before you return (a builder / fixer): the files you touched and every test file that names a thing you changed (grep
  `tests/` for each name), one file per pytest run; `python -m ruff check .`; `python -m ruff format --check .`;
  `python -m mypy src/`; `bandit -q -r src` (only a non-zero exit fails). Do NOT rebuild `lodestar/LODESTAR.pyz` (the lead does at
  carry-in): the lockstep tests of `tests/lodestar/test_lodestar_pyz.py` are EXPECTED red after you touch an archive member — name
  them, say "REBUILD NEEDED". ENVIRONMENT-ONLY reds (red on the untouched tree too; name them, never chase them): the two
  `pdfdetach` tests of `tests/reports/test_pdf_export.py`; `tests/web/test_onepager_caption_browser.py …[3]` / `[40]`;
  `tests/web/test_r10_performance_contract.py …[jarvis]`; the hang `test_mutation_schedule_forms_left_to_navigate_are_counted`.
- A VERIFIER names each finding PRODUCT (the program is wrong against its oracle or a law), TEETH (a mutant that changes behaviour
  and survives every test — show the behaviour), TEXT (a false sentence that ships), or NOTE; each with a reproducer and its
  printed line; and fixes nothing.
- NOTES `$B/notes/<id>.md` AS YOU GO (done / each red-green pair / in progress / exact next step / UNVERIFIED); if it exists a
  predecessor was stopped: read it, VERIFY by running (its scratch is gone — see above), keep what verifies, continue.
  RETURN FILE `$B/notes/<id>-RETURN.md` (under 300 words) AND your structured answer — keep the structured answer TERSE (it lands in
  the lead's context: one or two lines per field; the detail lives in your notes): status; what was built or checked (names);
  pins moved; files changed; "REBUILD NEEDED" or not; the gate's lines; UNVERIFIED; `lead_ruling_needed` (empty when nothing
  needs the lead). Take every time you write from `date -u`.
