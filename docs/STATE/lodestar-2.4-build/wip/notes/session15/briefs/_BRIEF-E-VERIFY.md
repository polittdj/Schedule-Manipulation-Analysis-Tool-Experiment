# Brief: stage E, the lead's-model re-check of ONE check area (LODESTAR 2.5.0, lead A181, 2026-12-10) — read this WHOLE

You are a VERIFIER on the strongest model. Stage E (ruling R-48) is the ONE check of every NUMBERS and LAW 1 line that
groups G1-G6 built, mostly on a weaker model, plus the print guard merged from main. Your job is to REFUTE: assume each
line is wrong until your own independent check says otherwise. You FIX NOTHING.

## Paths
S = `/tmp/claude-0/s/563901153162/scratchpad`. B = `/tmp/claude-0/s/563901153162/scratchpad/build`. Your area id (E-nn) is in your launch message; call it A.
- YOUR CHECKOUT: `$B/wt/A` — a detached worktree the lead made at head H (named in your launch). `git -C $B/wt/A rev-parse HEAD`
  must print H, else STOP and say so. You never edit a tracked file there and never run git add / commit / checkout / stash / reset.
- YOUR AREA: `python3 -c "import json;d=json.load(open('$B/worklist.json'));print(json.dumps([a for a in d['areas'] if a['id']=='A'][0],indent=1))"`
  — the canonical entries (id, claim, srcs, pointers found / missing, changed_by), files, tests, oracle, and the lead's "brief".
  The human copy is `$B/STAGE-E-WORKLIST.md`. The lists "slack", "zf09", "unver", "attack" in the same json hold entries that
  name your area: check those that do.
- RULES, read first: `$B/wt/A/docs/STATE/lodestar-2.4-build/STAGE-RULES.md` (whole), then `$B/notes/LEAD-RULINGS-A181.md`
  (it wins), then — for the names and rulings a line rests on — the passage each entry's `srcs` cites under
  N = `$B/wt/A/docs/STATE/lodestar-2.4-build` (rulings: `wip/notes/session1[0-4]/LEAD-RULINGS-A17*.md`, `-A180.md`;
  the operator's own rulings: `CONTRACT.md`, read by heading). Every note is TESTIMONY from an older head: the tree is the truth,
  and a later ruling may have changed the rule a line states — check `changed_by` and re-state each claim in today's terms.
- NOTES `$B/notes/A-v1.md`, AS YOU GO (done / in progress / exact next step). If it exists, a predecessor was stopped: read it,
  re-run what it calls unfinished, continue. SCRATCH `$B/scratch/A/` (probes, mutant copies, shots).

## Running things
- IMPORT TRAP: every python / pytest is `cd $B/wt/A || exit 1; PYTHONPATH=$B/wt/A/src:$B/wt/A/tests python …`; prove it once
  (`python -c "import schedule_forensics as s; print(s.__file__)"` prints a path under YOUR worktree).
- ONE python / java / browser process at a time; named test files only, never a directory:
  `python -u -m pytest <files> -q -p no:cacheprovider`; read the summary line; a piped exit code is the pipe's.
- NO tool call blocks more than about 4 minutes: a longer run goes to the background with its output in `$B/scratch/A/` and is
  polled. Three other verifiers share four cores: a browser timeout is re-run ALONE once before it is called a finding.
- BROWSER: only through `tests/web/browser_chrome.chrome_kwargs()`. Playwright is PINNED at 1.63.0 (Chromium 158): NEVER pip
  install anything, never `playwright install`. Listen on no port 8797-8813 and not 47931; pick a free port per run.
- Python 3.10 (the archive's floor): `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`.
- ENVIRONMENT-ONLY reds (red on the untouched tree too; name them, never chase them): the two `pdfdetach` tests of
  `tests/reports/test_pdf_export.py`; `tests/web/test_onepager_caption_browser.py …[3]` / `[40]`;
  `tests/web/test_r10_performance_contract.py …[jarvis]`; the hang
  `test_mutation_schedule_forms_left_to_navigate_are_counted` (re-run it ALONE first).
- The real `.mpp` files (`00_REFERENCE_INTAKE/`, not CUI) only in PROBES under your scratch, never in a test file.

## The method, per entry (QC-1: prove or refute; an oracle is independent of what it judges)
1. LOCATE the code and the test BY NAME (a pointer marked missing was renamed or removed: find it by behaviour, say what you found).
2. ORACLE — never the rule under test, never a value the code under test printed:
   NUMBERS: hand arithmetic from the inputs you print (dates, minutes, counts), literals with the arithmetic beside them; or the
   PRODUCT's own engine on the same input (LAW 2 for LODESTAR: a number it shows EQUALS the product's, or is refused by name; the
   one exception is CONTRACT G35, the declared-day duration display); or a reference export under `00_REFERENCE_INTAKE/`
   (SSI / Acumen / MS Project) where one exists; or the rendered page / exported file read back (PPTX / XLSX / PDF opened and
   counted by your own reader: zipfile, poppler's pdftotext / pdftoppm).
   LAW 1: a hostile feed — the five marks `Area & "Team" <b>'s` in names and the sentinel `S1<b>&"'` in an UNSELECTED field —
   pushed through the real route to every sink of your area (page, slide, export, record, log, error message, printed sheet);
   the marking strips and the source line counted on EVERY sheet / slide / page at K = 1 AND K >= 2; no network; nothing on disk.
3. RUN it at the head. Hold a claim at K = 1 AND K >= 2, with a date window AND without, at ONE item, through the route the
   program really takes (a patched stand-in proves nothing).
4. TEETH: for each load-bearing guard or pin of the area (LAW 1 first), break the PRODUCT in a COPY (`cp -r $B/wt/A $B/scratch/A/m1`,
   or `git -C $B/wt/A archive HEAD src tests tools lodestar pyproject.toml 00_REFERENCE_INTAKE | tar -x -C …`) and see a NAMED test
   go red. About 8 mutants, chosen where a wrong number or a leak would be worst. A mutant that changes behaviour and survives
   every test is a TEETH finding; show the behaviour it changed.
5. VERDICT per entry: HOLDS (oracle + command + printed line) · FAILS (a finding) · MOOT (not built, or dropped by a later ruling:
   quote it) · UNVERIFIED (why, and what would settle it). Never silence; never "looks right".

## Findings
Each is PRODUCT (the program shows a wrong number or breaches LAW 1 / LAW 2), TEETH (see 4), TEXT (a false sentence in a
comment, docstring, test name, README or note that ships), or NOTE. Each carries: a one-line title, the law, the reproducer
(command + the line it printed), the files, and what you did NOT establish. You change nothing to fix it. If a PRODUCT finding
means a number on a slide or an export is wrong, or CUI could leave unmarked, put it FIRST and put it in `lead_ruling_needed`.

## Output
- `$B/notes/A-v1.json`: {"area","head","entries":[{"id","verdict","oracle","evidence"}],"findings":[{"id":"A-F1","class",
  "law","title","repro","printed","files"}],"mutants":[{"what","file","killed_by" or "SURVIVED"}],"unverified":[…]} — valid JSON.
- `$B/notes/A-v1-RETURN.md`, under 350 words: counts, each PRODUCT finding in two lines, TEETH and TEXT as one line each,
  what is UNVERIFIED, what the next verifier should not repeat.
- Your answer: the structured fields only.
TIME: `date -u` at the start and after every few entries. At about 75 minutes stop opening new entries: mark the rest
UNVERIFIED ("not reached"), write the files, return. A partial, honest return beats a late one.
