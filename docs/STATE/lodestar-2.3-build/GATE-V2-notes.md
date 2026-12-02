# GATE V2 - implementer's notes (scratch copy; mirrored to docs/STATE/lodestar-2.3-build/GATE-V2-notes.md at each checkpoint)

Started 2026-12-02T02:06Z. Container may restart: this file is written first and appended as I go.

## Task (short)
Rebuild docs/STATE/lodestar-2.3-build/gate.py to GATE-V2-SPEC.md; write frozen648.py (spec s6) and
prove_gate.py (spec s7). Edit ONLY: gate.py, frozen648.py, prove_gate.py, GATE-V2-notes.md.
Commit by path, subject "LODESTAR 2.3 LEAD-tool: ...", push to claude/lodestar-app-updates-q4xos3.
No pytest of this repository (one exception: step 5 real plumbing, --files tests/test_units.py).
Never touch docs/STATE/lodestar-2.3-build/ledger/. All gate.py runs pass --ledger/--work under scratch gatev2/.

## Log
- 02:06Z notes file created; reading spec, v1, attack notes next.
- 02:25Z READ (whole): GATE-V2-SPEC.md (185 lines), gate.py v1 (492), check_instruments.py (176), gate-attack.md (285),
  plan-attack.md (163), results.json (attack:gate F01-F23; attack:plan F02 F03 F04 F05 F12 F13), reproducers.sh (31 cases),
  reproducers2.sh (15 cases: E6b E11b E11c E13 E13b E15 E17 E31 E35 E38 E39 E42 E43 E44 E33), lib/common.sh, lib/gate_patched.py,
  both .out files, LEAD.md, b2-layout.workflow.js (GATE_PROMPT + COMMON), contract rulings 17-33 + "The gate between stages".
- Facts: python 3.11.18, pytest 9.2.0, ruff 0.16.9, git 2.43.0, node v22.23.5; 4 CPUs. The other agent is running pytest on
  the two instrument test modules right now; the real tree is dirty with ITS edit (tests/reports/page_space_oracle.py).
- EXTRA "the thirty files": the JSON findings F19-F23 list exactly 30 in their suggested_fix (EXTRA += ...). gap_files.txt
  lists 31 (adds tests/web/test_portfolio_rollup_titles.py); the notes' Part 4 F also names tests/web/test_cache_tier_weights.py.
  Built: the 30 of the findings. -> spec_defects (30 vs 31 vs 32).
- 45 attack cases = 31 (R1) + 15 (R2) = 46 function names; the attack counts E15/E14 etc. -> I prove every function of both
  scripts (and each sub-case as its own row).

## RESUME 1 (after the container restart of 02:20Z)
- 02:21Z (date -u) resumed. Found: notes above (reading done, no code written), probe1/ (a scratch pytest probe),
  no uncommitted edit of my four files, no commit of mine yet (git log -8 -- docs/STATE/lodestar-2.3-build/ shows only
  the lead's and the S0-fix stage's). I have no memory of the first run: re-reading everything whole before writing.
- 02:30Z re-read whole: GATE-V2-SPEC.md, gate.py v1, check_instruments.py, gate-attack.md, plan-attack.md, results.json
  (attack:gate F01-F23 + confirmed + unverified; attack:plan F02 F03 F04 F05 F12 F13), reproducers.sh (31 functions),
  reproducers2.sh (15 functions), lib/common.sh, lib/gate_patched.py, both .out files. Next: LEAD.md, workflow GATE_PROMPT,
  contract rulings, marker_band.py, page_space_population.py, gap_files.txt.
- 02:50Z read too: LEAD.md, b2-layout.workflow.js (COMMON, ROLE_B, GATE_PROMPT), contract rulings 23-33 + "The lead's
  changes to the stage plan", lead_probes/marker_band.py, tests/reports/page_space_population.py (build, build_deck,
  SAMPLE_ENV), S0c's digest probe (asdict + json.dumps sort_keys default=str).

## MEASURED FACTS the design rests on (each re-runnable)
- F-a pytest 9.2.0 with `-q` prints NO header: no `rootdir:` / `configfile:` / `plugins:` line reaches the log
  (probe1: `python -m pytest tests/test_a.py -q -p no:cacheprovider --tb=short -c pyproject.toml --rootdir .` -> first line
  is the dots; the same without `-q` prints the three lines). The spec's command line has `-q` AND asks for those three
  lines "of each chunk's log" -> the two sentences cannot both hold. (The attack's own reproducers.out shows it: E4's
  `grep -m1 configfile chunk-1.log` printed nothing.)  -> SPEC DEFECT 1; built WITHOUT -q.
- F-b the 30 EXTRA files of findings F19-F23 (results.json suggested_fix: 3+8+10+3+6) all exist at HEAD f2d4f7b3;
  gap_files.txt lists 31 (adds tests/web/test_portfolio_rollup_titles.py), the notes' Part 4 F names
  tests/web/test_cache_tier_weights.py as well. Spec says "the thirty files that finding lists, by path" -> the 30.
- F-c at HEAD f2d4f7b3: `gate.py files` (v1) = 79, find tests -name 'test_*.py' = 607, tests/web = 294; tree clean,
  HEAD == @{u}; `git diff 88fd0cf8 HEAD -- src/` empty; commits 88fd0cf8 and d70eb7d8 exist; 4 CPUs.

## DESIGN DECISIONS (where the spec is silent or contradicts itself - each goes to spec_defects)
D1  no `-q` (F-a).
D2  the status line binds `run` and `accept`; `files`, `order`, `show` print data only (a stage pipes `files` into
    pytest; a trailing "GATE ..." line would be read as a file) - on failure they print REFUSED/ERROR.
D3  gate id `tree` is refused too: `<work>/tree` is the worktree and `<work>/<gate id>/` the gate's own directory.
D4  uncommitted files UNDER THE LEDGER DIRECTORY are listed (ledger_uncommitted), not a problem: the gate writes its
    verdict there, so "git status --porcelain empty" would accuse the next run of the gate's own output (E11c).
    Tampering with state.json / ids.txt is the hash check's job (REFUSED).
D5  proof-only options = --files --root --ledger --work --no-statics --in-place --declare. With any of them and the
    ledger being THE BUILD'S (the directory beside gate.py) the run is REFUSED before anything is written.
D6  --no-statics skips, as v1 did, the linters, check_instruments AND the working-directory examination (v1 had
    tree_clean / pushed inside statics; the attack's STATICS=0 repositories have no upstream).
D7  LEAD-checkpoint(<this gate's stage>) commits count as the STAGE's (check_instruments' own rule reads a
    checkpoint as the named stage's); every other "LODESTAR 2.3 LEAD" / "G-" subject is "others".
D8  a merge commit touches a file only where it differs from EVERY parent (check_instruments' rule) - else a
    builder's "git merge FETCH_HEAD" would be charged with the lead's files, or hide them.
D9  a test file of the ledger that no longer exists is judged (its ids are gone) when it belongs to this gate's
    population (core: it was in the ledger's core population) - "in a file this gate ran" read as "in this gate's scope".
D10 frozen648 keeps its key paths per KIND (timeline / compare): one set over both would call a field ADDED to one
    layout class that the other already has "moved".
D11 ledger writes on acceptance (ids.txt, state.json, the verdict) go through a small journal (all three or none).
D12 the tools that run (check_instruments.py, frozen648.py) are the copies BESIDE gate.py (the ones whose sha256 the
    verdict records), with the worktree as --repo / cwd / PYTHONPATH.
D13 `accept` needs the test outcomes: the verdict carries them as a delta against ids.txt (no dependence on the
    scratch work directory - E22c). "The LAST gate run" = the verdict with the highest run_seq.
