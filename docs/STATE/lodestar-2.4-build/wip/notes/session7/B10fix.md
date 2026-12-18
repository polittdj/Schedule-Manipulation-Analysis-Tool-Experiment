# B10fix — TESTS ONLY: the three test gaps B10's verifier found (V1, V2/V2b, V3/V11)

Builder, session 7 (A173), 2026-12-04. Started 19:34Z (`date -u`). No predecessor notes existed (fresh start).
Worktree: /tmp/claude-0/s/145695053445/scratchpad/build/wt/B10fix (detached at 0fa9be0a, clean at start).
Scratch:  /tmp/claude-0/s/145695053445/scratchpad/build/scratch/B10fix/
Import proof: `cd <wt> && PYTHONPATH=<wt>/src python -c "import schedule_forensics as s; print(s.__file__)"`
  -> /tmp/claude-0/s/145695053445/scratchpad/build/wt/B10fix/src/schedule_forensics/__init__.py  (Python 3.13.18)
  (without PYTHONPATH it resolves to the MAIN tree's src: the trap is real.)
B10's test files (git show f508df14 --stat): tests/lodestar/test_lodestar_bounds.py (NEW there),
  tests/reports/test_schedule_read.py (+146), tests/reports/test_onepager_fill_and_fit.py (+17). I own ONLY these.
  src is NOT mine: no file under src/ changes.

## Status: DONE — see the last sections ("FINAL", "Extra checks", "UNVERIFIED"); the sections between are the
## history in order, each with its command and summary line. Reading done first: B10-verify.md, B10.md, CONTRACT G31/G36,
## the four src files B10 changed, the three B10 test files.

## Step 1 DONE (19:39Z) — the verifier's five mutants SURVIVE today's unchanged tests (the red, reproduced)
Tool: scratch/B10fix/tools/mutate.py (a scratch COPY of <wt>/src per mutant under scratch/B10fix/mut/<id>/src, exact-text
edits whose occurrence count is asserted, then ONE pytest over the worktree's own test files with PYTHONPATH=<copy>/src;
the import path of each run is recorded: every one printed a path inside its copy). Spec: tools/mutants_verifier.json.
Result file: scratch/B10fix/mut_verifier_before.json (+ mut/<id>.out). `diff -r` of each copy against <wt>/src shows
exactly the mutated line(s) and nothing else (CONTROL: identical).
- baseline on the worktree (unchanged): `cd <wt> && PYTHONPATH=<wt>/src python -u -m pytest tests/reports/test_schedule_read.py
  tests/lodestar/test_lodestar_bounds.py tests/reports/test_onepager_fill_and_fit.py -q -p no:cacheprovider` -> "315 passed in 18.17s"
- CONTROL (unmutated copy; + tests/lodestar/test_lodestar_intake.py) -> "353 passed in 17.90s" (no environmental red from a scratch src here)
- V1  ({MAX_SCHEDULE_ELEMENTS:,} and {MAX_SCHEDULE_TASKS:,} -> no `:,`)  on schedule_read + bounds + intake -> "317 passed in 16.89s" SURVIVED
- V2  (`tag == "Task" or tag.endswith("}Task")` -> `tag.endswith("}Task")`) on schedule_read -> "269 passed in 16.12s" SURVIVED
- V2b (`tag == "Tasks" or tag.endswith("}Tasks")` -> `tag.endswith("}Tasks")`) on schedule_read -> "269 passed in 14.45s" SURVIVED
- V3  (lodestar_history._key: `return entry[0]` -> `return entry[0][:1]`) on bounds + fill_and_fit -> "46 passed in 2.53s" SURVIVED
- V11 (lodestar_schedule.bound's `stays`: `all(` -> `any(`) on bounds + fill_and_fit -> "46 passed in 2.12s" SURVIVED
## Next step: QC-3 the plan for each test (premises probed on the pristine tree), then write the three tests.

## QC-3 — the plan, its load-bearing premises, and what the probes said (pristine worktree; probes in scratch/B10fix/probes/)
PLAN: three tests, each by a name that says its claim, in the two B10 files that own the rule (no src change):
  T1 (V1) tests/reports/test_schedule_read.py — each cap AT ITS REAL VALUE (caps NOT patched), a document one past it,
     the exact sentence typed as a literal ("200,000" / "5,000,000").
  T2 (V2/V2b) tests/reports/test_schedule_read.py — the task cap counts the rows whatever namespace the document's tags
     carry, or none (parametrized by shape).
  T3 (V3/V11) tests/lodestar/test_lodestar_bounds.py — a fifth schedule held by Compare's cache key ALONE, behind EITHER
     of its two documents, drops the entry (through perform, as the file's other tests).
Premises attacked:
- P1 (T1) "one past each real cap is refused by those exact words, affordably" — probes/real_caps_cost.py, one process a case:
    200,001 `<Task><UID>k</UID></Task>` (5.9 MB): REFUSED "…more than 200,000 tasks…" in 0.33 s, +45 MiB.
    5,000,001 elements (20.0 MB of `<a/>`), the real tree builder: REFUSED "…more than 5,000,000 XML elements…" 4.67 s, +452 MiB.
    the same with a builder that builds nothing: 2.46 s, +2 MiB.   Under `coverage run` (branch, as CI): 10.86 s / 8.44 s / tasks 0.72 s.
    => HOLDS. DECISION: the task half runs with NOTHING patched; the element half keeps the real cap and swaps the tree
    builder for one that counts what it is handed and builds nothing (the file's own `sr.ET.TreeBuilder` seam, as
    `_Watching`): the census refuses BEFORE it hands the element on, so the builder cannot move the count or the words;
    saves ~450 MiB a run and gives the count handed over at the real value. (Slowest neighbours in the file: 2.2-3.5 s.)
- P2 (T2) "an un-namespaced <Project> is a real input class and the census counts there" — probes/ns_probe.py:
    SIX shapes are each READ by BOTH the product importer and the reader (4 tasks): default MS namespace; none; a prefix;
    a FOREIGN default namespace; a plain table with namespaced rows; a namespaced table whose rows are plain (xmlns="").
    Pristine: every shape 3 rows read / 4 refused at a cap of 3.  V2: "none" and "plain rows under a namespaced table"
    READ 4.  V2b: "none", "plain table, namespaced rows" and "the table un-namespaced" READ 4.
    => HOLDS, and WIDER than the brief: the reader drops EVERY namespace, so the census has four table/row combinations
    and any namespace URI to count in. T2 is parametrized over the shapes (the two mixed ones kill V2 and V2b apart).
- P3 (T3) "the scenario is reachable and the entry is dropped" — probes/compare_key_probe.py (perform) AND
    probes/real_route_probe.py (the REAL server: multipart uploads, GET of the page, the studio's /api/undo sent from the
    Timeline): pristine -> after the 4th file alive=4 and the Compare entry STAYS; after the 5th alive=4 and it is
    DROPPED, both orders. V3 -> order "current" (the stray behind key[1]) alive=5, entry present; order "prior" 4.
    V11 -> alive=5 in BOTH orders. Real route identical to perform. After /api/undo from the Timeline the cache pages
    are ['compare', 'onepager']: the server lays out only the page asked for (read in lodestar_studio.page_model too).
    => HOLDS (the verifier's scenario B re-verified on 0fa9be0a through the real route; the mirrored order is new).
- FELL / replaced: none of the three plans' premises fell. One side observation (NOT one of the three gaps): with unmapped
  documents `onepager_compare_layout` returns None — so the existing
  test_a_cache_hit_lets_go_of_the_first_keys_document's Compare line `assert _render(st, "compare") is clay` compares
  None with None (to be confirmed by a probe below; for the lead).

## Tests WRITTEN (19:54Z) — green on the tree, the verifier's five mutants RED by name
Files changed (additions only so far: `git diff --numstat` = 71/0 bounds, 163/0 schedule_read; ruff check + format clean):
- tests/reports/test_schedule_read.py: `import re`; NEW
  * test_the_task_cap_at_its_real_value_is_refused_in_words_that_separate_its_thousands (T1a: nothing patched, 200,001 rows)
  * class _Counting (a tree builder that counts and builds nothing; `close` = "no cap refused the document")
  * test_the_element_cap_at_its_real_value_is_refused_in_words_that_separate_its_thousands (T1b: the cap NOT patched,
    5,000,001 elements, only the builder swapped; the builder is handed exactly 5,000,000)
  * _MS_PROJECT, _TAG_SHAPES (6 shapes -> the namespace of root / table / row), _shaped(), _namespace()
  * test_the_task_cap_counts_the_rows_whatever_namespace_the_tags_carry[<shape>] (T2, 6 params; each shape PINNED by the
    std-lib parser, read by the product importer AND the reader, at-cap read, past-cap refused, blank rows, elsewhere)
- tests/lodestar/test_lodestar_bounds.py: `import pytest`; NEW
  * test_a_fifth_schedule_behind_either_document_of_compares_cache_key_drops_the_entry[prior|current] (T3; a MAPPED pair,
    a real slide laid out; the stray's schedule shown to be held by the cache key alone; 4th stays, 5th drops; re-laid out)
GREEN on the tree: `pytest tests/reports/test_schedule_read.py -k "real_value or whatever_namespace or past_the_task_cap or
  past_the_element_cap or comes_near"` -> "11 passed, 266 deselected in 7.70s" (element real-value test 3.0 s, task 0.34 s);
  `pytest tests/lodestar/test_lodestar_bounds.py` -> "12 passed in 1.38s".
RED under the verifier's mutants (tools/mutants_verifier.json -> mut_verifier_after.json, mut/<id>.out; T3 was still a loop
  over both orders in this run — re-run below after it became two params):
- CONTROL (unmutated copy) -> "362 passed in 18.63s"
- V1  -> "2 failed, 324 passed in 18.52s": T1a "- …more than 200,000 tasks… / + …more than 200000 tasks…",
        T1b "- …5,000,000 XML elements… / + …5000000 XML elements…"
- V2  -> "2 failed, 275 passed in 20.49s": T2[no namespace at all], T2[a prefixed table of plain rows]: "DID NOT RAISE ScheduleError"
- V2b -> "2 failed, 275 passed in 17.97s": T2[no namespace at all], T2[a plain table of prefixed rows]: "DID NOT RAISE ScheduleError"
- V3  -> "1 failed, 46 passed in 2.17s": T3 "AssertionError: current / assert 5 == 4"
- V11 -> "1 failed, 46 passed in 2.28s": T3 "AssertionError: prior / assert 5 == 4"
Side observation CONFIRMED (probes/clay_probe.py): in the existing test_a_cache_hit_lets_go_of_the_first_keys_document the
  Compare half's `clay` is None (an unmapped pair draws nothing), so `assert _render(st, "compare") is clay` is `None is
  None`; the line after it (the key's [0][1] is the slot's document) is the one with teeth. NOT changed (not one of the
  three gaps): for the lead. T3 maps its pair and asserts the slide is not None.
PRISTINE FARM for "today's tests": scratch/B10fix/farm = `git archive HEAD tests pyproject.toml` + a symlink to the
  worktree's 00_REFERENCE_INTAKE (the 4 test files cmp-identical to HEAD).
## Next step: own mutants (tools/mutants_own.json) — each on the FARM (today's tests: does it survive?) and on the new files (RED by name).

## REVISED after self-review (20:03Z-20:06Z) — the tests as they now stand
- T1a now a BOUNDARY PAIR at the real value, nothing patched: 200,000 rows (one task + 199,999 blank rows) are READ
  ([1]); one blank row more is refused by the exact sentence. Why: with only a past-cap document a cap firing EARLY at
  the real size was not seen (own mutant O1g). Cost measured (probes/at_cap_cost.py): at-cap read 0.74 s, +94 MiB
  (a fully minimal at-cap schedule would cost 2.6 s, +180 MiB).
- T3 became two params ([prior-0], [current-1]) instead of a loop (each order red by its own name), and lays the
  Timeline out after the last drop too (as the server would).
- Two EXISTING docstrings re-pointed (they said "one scratch probe runs it at its real value"; now they name the new
  test). NO existing test's code changed: tools/ast_unchanged.py (AST of HEAD vs the worktree, docstrings dropped) ->
  "removed defs: [] / defs whose CODE changed: [] / docstring ONLY changed: [test_a_file_past_the_task_cap_is_refused_by_name,
  test_a_project_of_tiny_elements_past_the_element_cap_is_refused_by_name] / RESULT: no existing code changed" for the
  three B10 test files (the checker itself seen to flag a code edit by name and to separate a docstring-only edit).
  `git diff --numstat`: 74/0 tests/lodestar/test_lodestar_bounds.py, 175/4 tests/reports/test_schedule_read.py.

## FINAL red/green on the final test files (20:06Z-20:08Z)
GREEN on the tree: `pytest tests/reports/test_schedule_read.py tests/lodestar/test_lodestar_bounds.py -k "real_value or
  whatever_namespace or past_the_task_cap or past_the_element_cap or comes_near or behind_either"` -> "13 passed, 276
  deselected in 9.91s" (T1b 3.76 s, T1a 1.89 s, T3 0.04 s each).
RED, the verifier's mutants (tools/mutants_verifier.json -> mut_verifier_final.json; logs mut/<id>.final.out):
- CONTROL (unmutated copy; schedule_read + bounds + intake + fill_and_fit) -> "363 passed in 21.53s"
- V1  -> "2 failed, 325 passed in 20.83s": T1a "- …more than 200,000 tasks… / + …200000 tasks…"; T1b "- …5,000,000 XML
        elements… / + …5000000 XML elements…"
- V2  -> "2 failed, 275 passed in 17.84s": T2[no namespace at all], T2[a prefixed table of plain rows] "DID NOT RAISE ScheduleError"
- V2b -> "2 failed, 275 passed in 19.54s": T2[no namespace at all], T2[a plain table of prefixed rows] "DID NOT RAISE ScheduleError"
- V3  -> "1 failed, 47 passed in 2.26s": T3[current-1] "assert 5 == 4"  ([prior-0] green: V3 does see a key's first value)
- V11 -> "2 failed, 46 passed in 2.13s": T3[current-1] and T3[prior-0] "assert 5 == 4"
(before the tests existed, same mutants, same files: 317 / 269 / 269 / 46 / 46 passed — step 1 above.)

## OWN mutants (tools/mutants_own.json) — on TODAY'S tests (the pristine farm at HEAD: mut_own_before.json, mut_own_before_fg.json)
- CONTROL on the farm -> "353 passed in 18.35s" (the farm behaves as the worktree did before the change)
- O1a element sentence alone without `:,` -> "307 passed" SURVIVED | O1b task sentence alone -> "307 passed" SURVIVED
- O1c both separators `_` -> "307 passed" SURVIVED
- O1d task cap two rows LATE at real size only (`> MAX + MAX // 100_000`) -> "269 passed" SURVIVED
- O1e element cap five LATE at real size only (`> MAX + MAX // 1_000_000`) -> "269 passed" SURVIVED
- O1f element cap five EARLY at real size only -> "269 passed in 18.08s" SURVIVED
- O1g task cap two rows EARLY at real size only -> "269 passed in 14.72s" SURVIVED
- O2a row count knows the MS Project namespace only -> "269 passed" SURVIVED | O2a2 the table likewise -> "269 passed" SURVIVED
- O2b a plain <Task> counted wherever it stands at that depth -> "269 passed" SURVIVED
- O2c a plain <Tasks> re-opens the count for a second table -> "269 passed" SURVIVED
- O3a bound()'s `stays` judges a key by its first document alone -> "46 passed" SURVIVED
- O3b an entry kept whenever a document of its key holds a schedule a slot holds -> "46 passed" SURVIVED
- O3c `_key` -> entry[0][1:] (V3's mirror) -> "3 failed, 43 passed": KILLED by today's tests already (no new teeth shown by it)
=> 13 of my 14 survive today's tests: the same three gaps, wider than the five the verifier named.
## Next step: the 14 own mutants on the FINAL files (the earlier run, on the pre-revision files, was all RED: mut_own_after.json).

## OWN mutants on the FINAL files (20:13Z; tools/mutants_own.json -> mut_own_final.json, logs mut/<id>.final.out) — ALL RED by name
- CONTROL -> "363 passed in 21.80s"
- O1a -> "1 failed, 314 passed": T1b ("- …5,000,000 XML elements… / + …5000000…")
- O1b -> "1 failed, 314 passed": T1a ("- …200,000 tasks… / + …200000 tasks…")
- O1c -> "2 failed, 313 passed": T1a ("200_000"), T1b ("5_000_000")
- O1d (two rows late)  -> "1 failed, 276 passed": T1a "DID NOT RAISE ScheduleError"
- O1e (five late)      -> "1 failed, 276 passed": T1b "AssertionError: no cap refused the document: it was parsed to its end"
- O1f (five early)     -> "1 failed, 276 passed": T1b "assert 4999995 == 5000000 (_Counting.started)"
- O1g (two rows early) -> "1 failed, 276 passed": T1a — the at-cap read raised the cap's ScheduleError
- O2a, O2a2 -> "1 failed, 276 passed" each: T2[a default namespace that is not MS Project's] "DID NOT RAISE"
- O2b -> "2 failed, 275 passed": T2[no namespace at all], T2[a prefixed table of plain rows] (the rows ELSEWHERE were counted: ScheduleError)
- O2c -> "2 failed, 275 passed": T2[no namespace at all], T2[a plain table of prefixed rows] (a second table's rows were counted)
- O3a -> "1 failed, 47 passed": T3[current-1] "assert 5 == 4" (line 347: after the FIFTH file)
- O3b -> "2 failed, 46 passed": T3[current-1], T3[prior-0] "assert 5 == 4"
- O3c -> "4 failed, 44 passed": T3[prior-0] + the three existing tests that already killed it
BY-ONE boundary mutants (tools/mutants_own_byone.json; 20:16Z): one row / one element LATE or EARLY at the real size only
  (`> MAX ± MAX // MAX`), on today's tests (farm): O1d1, O1g1, O1e1, O1f1 each "269 passed" SURVIVED; on the final files
  each "1 failed, 276 passed": O1d1 T1a "DID NOT RAISE"; O1g1 T1a (the 200,000 refused); O1e1 T1b "no cap refused the
  document"; O1f1 T1b "assert 4999999 == 5000000". => at their real values both caps' boundaries are pinned to the unit.
TEST-INSTRUMENT mutant TI1 (scratch copy of the tests, farm2; the worktree's src): `_shaped` silently building plain rows
  for "a plain table of prefixed rows" -> "1 failed, 5 passed, 271 deselected": the shape pin
  `('', '', '') == ('', '', 'http://schemas.microsoft.com/project')` — a wrong shape cannot pass for the named one.
## Next step: THE GATE (my three files; test_record_2_2.py; test_lodestar_server.py; ruff check ., ruff format --check ., mypy src/).

## GATE, first pass (20:17Z-20:20Z, on the files as they stood then — re-run below on the final bytes)
- B10's three files: "325 passed in 24.26s" | test_record_2_2.py "22 passed in 2.73s" | test_lodestar_server.py "173 passed in 32.98s"
- `ruff check .` All checks passed! | `ruff format --check .` 1604 files already formatted | `python -m mypy src/` Success: no issues in 195 source files
- Python 3.11.15 (CI's other interpreter; scratch venv scratch/B10fix/venv311, `uv pip install -c constraints/known-good.txt
  pytest pytest-cov pydantic fastapi uvicorn jinja2 python-multipart httpx`, PYTHONPATH=<wt>/src): the three files "325 passed in 32.49s"
- COST under coverage, as CI runs the suite (`--cov=schedule_forensics`, branch): 3.11 -> T1b 13.00 s, T1a 5.02 s;
  3.13 -> T1b 8.07 s, T1a 3.12 s. Without coverage (3.13): T1b ~3.0-3.8 s, T1a ~1.9 s; the file 18 s -> 24 s. FOR THE LEAD.

## Later refinements (20:20Z-20:25Z) and what each was checked by
- T2's id "a default namespace that is not MS Project's" -> "another namespace by default" (`_ANOTHER = "urn:example:another"`).
- `_TAG_SHAPES` gained a 4th value, the row's start tag AS WRITTEN ("<Task>" / "<p:Task>"), asserted by `four.count(written) == 4`:
  the namespace triple alone could not tell "a prefix on every tag" from the default shape.
- its comment "Every tracked schedule has the first shape (43 of 43)" — COUNTED: probes/shape_census.py over `git ls-files`
  (plain / gzip / every zip member, the std-lib parser): 43 <Project> documents = 29 tests/fixtures + 14 00_REFERENCE_INTAKE,
  none elsewhere, ALL (MS, MS, {MS}) with an un-prefixed root tag (agrees with the verifier's census).
- T3's docstring says the same steps were run through the real server: probes/real_route_probe.py `mapped` (the studio's
  /api/mapping for both slots, real multipart uploads, GET pages, /api/undo from the Timeline): a slide laid out
  (items drawn [15, 13] / [13, 6]); tree -> 4 alive, entry dropped, both orders; V3 -> [current] 5 alive; V11 -> 5 both.
- T3: "held by the cache key ALONE" now excludes EVERY other holder (`_holders(st)` minus that key), not slots+past only.
- TEST-INSTRUMENT mutants (tools/test_instrument.py; a scratch copy of the tests, the worktree's src; logs mut/TI*.instrument.out):
  TI0 control "8 passed" | TI1 wrong shape (plain rows) -> red `['', '', ''] == ['', '', MS]` | TI2 "a prefix on every tag"
  silently the default document -> red `assert 0 == 4` (count of "<p:Task>") | TI3 `_Counting` counts nothing -> red
  `0 == 5000000` | TI5 the element document one short -> red `(4999934 + 66) == 5000001` | TI6 the at-cap rows one
  short -> red `199999 == 200000`.
- Main tree moved to c86d88c9 meanwhile: `git diff --stat 0fa9be0a c86d88c9 -- src tests lodestar tools pyproject.toml` is
  EMPTY (docs only) — everything measured here holds on that HEAD. B11's worktree (read-only look) does not touch B10's test files.
## Next step: the WHOLE battery again on the final bytes (verifier's, own, by-one), then the gate again, then return.

## FINAL — everything below is on the FINAL bytes (sha256, scratch/B10fix/final_sha.txt, checked before and after each run):
##   c5476ffafdc29929610e990a92bcbb1c43373df94a74c300ea2b8f6537dc4dcf  tests/lodestar/test_lodestar_bounds.py
##   428d01899d11737d6b77029c50eea10a687d013f1e4ea88bfc0f9caabad27e56  tests/reports/test_schedule_read.py
`git status --short`: only those two files (M). `git diff --numstat`: 73/0 bounds, 180/4 schedule_read (the 4 = two old docstring
lines' wording). tools/ast_unchanged.py: "defs whose CODE changed: []" in all three B10 test files; docstring-only: the two cap tests.
NEW TESTS (10 ids):
  tests/reports/test_schedule_read.py::test_the_task_cap_at_its_real_value_is_refused_in_words_that_separate_its_thousands        (T1a)
  tests/reports/test_schedule_read.py::test_the_element_cap_at_its_real_value_is_refused_in_words_that_separate_its_thousands     (T1b)
  tests/reports/test_schedule_read.py::test_the_task_cap_counts_the_rows_whatever_namespace_the_tags_carry[<6 shapes>]           (T2)
     shapes: the MS Project namespace by default | no namespace at all | a prefix on every tag | another namespace by default |
             a plain table of prefixed rows | a prefixed table of plain rows
  tests/lodestar/test_lodestar_bounds.py::test_a_fifth_schedule_behind_either_document_of_compares_cache_key_drops_the_entry[prior-0|current-1] (T3)
### RED, the verifier's mutants (20:26Z-20:28Z; mut_verifier_final.json, logs mut/<id>.final.out)
- CONTROL "363 passed in 20.67s" | V1 "2 failed, 325 passed in 19.85s" (T1a, T1b) | V2 "2 failed, 275 passed in 18.51s"
  (T2[no namespace at all], T2[a prefixed table of plain rows]) | V2b "2 failed, 275 passed in 18.17s" (T2[no namespace at all],
  T2[a plain table of prefixed rows]) | V3 "1 failed, 47 passed in 2.15s" (T3[current-1]) | V11 "2 failed, 46 passed in 2.48s"
  (T3[current-1], T3[prior-0])
### RED, own mutants (20:28Z-20:32Z; mut_own_final.json, mut_own_byone_final.json)
- CONTROL "363 passed in 20.36s"; O1a "1 failed, 314 passed" T1b; O1b "1 failed, 314 passed" T1a; O1c "2 failed, 313 passed" T1a+T1b;
  O1d, O1g "1 failed, 276 passed" T1a; O1e, O1f "1 failed, 276 passed" T1b; O2a, O2a2 "1 failed, 276 passed" T2[another namespace by
  default]; O2b "2 failed, 275 passed" T2[no namespace at all] + T2[a prefixed table of plain rows]; O2c "2 failed, 275 passed"
  T2[no namespace at all] + T2[a plain table of prefixed rows]; O3a "1 failed, 47 passed" T3[current-1]; O3b "2 failed, 46 passed"
  T3 both; O3c "4 failed, 44 passed" (T3[prior-0] + 3 existing).
- by-one: O1d1, O1g1 "1 failed, 276 passed" T1a; O1e1, O1f1 "1 failed, 276 passed" T1b.
- (on today's tests, the pristine farm: every one of these but O3c SURVIVED — recorded above.)
### GATE (20:33Z-20:34Z; PYTHONPATH=<wt>/src, one pytest at a time; outputs scratch/B10fix/gate_*.out)
- tests/reports/test_schedule_read.py + tests/lodestar/test_lodestar_bounds.py + tests/reports/test_onepager_fill_and_fit.py
  -> "325 passed in 19.84s" (was 315; T1b 2.43 s — the slowest in the file by 0.03 s)
- tests/reports/test_record_2_2.py -> "22 passed in 2.26s" | tests/lodestar/test_lodestar_server.py -> "173 passed in 32.10s"
- `ruff check .` -> "All checks passed!" | `ruff format --check .` -> "1604 files already formatted" | `python -m mypy src/` ->
  "Success: no issues found in 195 source files" (each command's own exit status 0, not a pipe's)
- Python 3.11.15, the three files -> "325 passed in 28.35s"
- `python tools/lodestar/build_lodestar.py --check` -> "lodestar/LODESTAR.pyz is current (1,608,523 bytes)": no rebuild (no src change).
## Status: DONE but for an optional floor-pins run (pytest 8.0.0) — in progress.

## Extra checks after the gate (20:36Z-20:37Z)
- FLOOR pins (CI's `floor` job's versions; scratch venv venv_floor, Python 3.11.15, `uv pip install -c constraints/floor.txt …`:
  pytest 8.0.0, pydantic 2.6.0, fastapi 0.110.2): the three files -> "325 passed, 1 warning in 29.10s" (the warning is
  starlette's own `import multipart` PendingDeprecationWarning at that pin).
- REAL ROUTE, what the operator's page carries (probes/real_route_caps.py: the real server, a multipart upload to
  /onepager/upload, then GET /onepager; the REAL tree builder):
    tree: 200,001 rows (9.5 MB, 0.6 s) -> the page carries "The file holds more than 200,000 tasks, the most a schedule may
          have; it was not read."; 5,000,001 elements (20.0 MB, 5.5 s) -> "The file holds more than 5,000,000 XML elements, …";
          an UN-NAMESPACED <Project> of 4 rows with the cap at 3 -> "…more than 3 tasks…", slot not loaded; of 3 rows -> read.
    V1:   the page carries NEITHER real-value sentence (they read 200000 / 5000000).
    V2:   the un-namespaced 4 rows are READ (slot loaded) with the cap at 3.
  => the verifier's real-route testimony for V1 and V2 re-verified on 0fa9be0a; the words on the page with the real builder
     are T1b's literal, so the `_Counting` swap does not change them.

## QC-3 — what FELL and was replaced (this stage's own plan)
1. T1a "one document past the cap is enough" FELL: a cap firing EARLY at the real size was unseen (own mutant O1g/O1g1
   survived the first draft) -> a boundary pair: 200,000 rows read, 200,001 refused.
2. "nothing patched" for the ELEMENT cap FELL to its cost (+452 MiB, ~4.7 s; 10.9 s under coverage): the cap stays real,
   only the tree builder is swapped (`_Counting`); in exchange the count handed over (5,000,000) is pinned at the real value.
3. T2 "an un-namespaced <Project>" was too narrow: the census has a table test AND a row test, and the reader drops ANY
   namespace -> six shapes; two own mutants (O2a/O2a2, a count that knows the MS Project namespace only) survived today's tests.
4. T2's namespace triple could not tell "a prefix on every tag" from the default shape -> the row tag as written is pinned too.
5. T3 as one looped test hid which order failed -> two params.
6. T3's docstring first claimed a real-route run of steps the probe had not made (it had not mapped the pair) -> the probe
   was extended (`mapped`) and re-run before the sentence was kept.
SURVIVED: every premise in "QC-3 — the plan" above (P1, P2, P3).

## UNVERIFIED
- GitHub Actions itself (the suite under CI's own fresh `pip install -e '.[dev]'`): NOT run. Locally: 3.13 (system), 3.11.15
  with constraints/known-good.txt, 3.11.15 with constraints/floor.txt — each "325 passed" for the three files.
- The whole suite and the coverage gates with these tests in: NOT run (brief: named files only). Measured for the new tests
  alone under `--cov`: about +18 s on 3.11 and +11 s on 3.13.
- B11's in-flight src (it edits lodestar_schedule.py / lodestar_actions.py): my tests NOT run against it (a tree being
  edited is not measured). T3 asserts no sentence; re-run tests/lodestar/test_lodestar_bounds.py once both are carried in.
- Windows; MS Project's own Save-As-XML (every tracked MSPDI is MPXJ-written or synthetic — the verifier's census and mine).
- O3c shows no NEW teeth (today's tests already killed it). Equivalent mutants: none found among mine.
## Status: DONE (20:37Z). No src change needed for any of the three gaps. No pin moved. No rebuild needed.
The diff as a file (convenience; identical to `git -C <wt> diff`): scratch/B10fix/B10fix.diff — `git apply --check` against the
MAIN tree's working copy (read-only check, nothing applied) -> its own exit status 0 at 20:37Z (main at c86d88c9).
