# P0 fixer — RETURN (A176, G1, P0). VERDICT: FIXED

Tree $B/wt/P0 (detached cc165f5). `git status --short`: still only the three new test files (`??`). No src change; no rebuild needed.
Import proved: `schedule_forensics` -> `$B/wt/P0/src/schedule_forensics/__init__.py` (printed by scratch/P0/f/d17repro.py).
Full diff of my fix: `$B/scratch/P0/f/fix.diff` (pre-fix copies: `$B/scratch/P0/f/*.OLD.py`).

## D-1 — CONFIRMED, FIXED
Re-checked with my own probe (`scratch/P0/f/d17repro.py`: a stand-in deck seam, `deck_json` and a `deck_notes` that repeats a note,
monkeypatched in-process; product untouched), through `build_deck` -> `judge_all`:
- before: `deck is dict: True` / `deck_words faults via build_deck: []`
- after:  `deck_words faults via build_deck: ["deck_words [deck] deck_notes holds 'Note A' 2 times"]`; one note: `[]`.

Fix (test files only):
- `tests/reports/deck_oracle.py`: new constant `OBJECT_NOTES = "_deck_notes_read_on_the_deck_object"`. `_d17_deck_words`: on a
  dict deck it judges the list carried under `OBJECT_NOTES` (not judged when absent, as before for a hand-built dict); on an object
  deck it calls `deck_notes` as before. Module docstring "WHAT IT READS" and the d.17 docstring say so.
- `tests/reports/deck_population.py::build_deck`: when it converts with `deck_json`, it first reads
  `layout_engine.deck_notes(deck)` on the Deck OBJECT (if the name exists) and hands it over as `{**dict, OBJECT_NOTES: notes}`.
  Imports `OBJECT_NOTES` from the oracle.
- Object-deck path still works (probe): `object deck ['A', 'A'] ["deck_words [deck] deck_notes holds 'A' 2 times"]`, `['A'] []`.

Two new twins in `tests/reports/test_onepager_deck.py` (after the d.17 twin):
- `test_a_note_twice_in_deck_notes_is_deck_words` — the clean twin with `OBJECT_NOTES` ["Note A","Note B"] passes strictly; with
  "Note A" twice -> `["deck_words"]`.
- `test_build_deck_hands_d17_what_deck_notes_read_on_the_deck_object` — the population path: stand-in seam / `deck_json` /
  `deck_notes` via `monkeypatch` (raising=False), five-task case; exact `["deck_words [deck] deck_notes holds 'Note A' 2 times"]`,
  then one note -> no deck_words.

## Red before green (scratch copy of tests/ at $B/scratch/P0/f/red, src from the tree)
- OLD oracle (+ only the constant, so the red is behaviour, not an AttributeError) + OLD population:
  `AssertionError: assert [] == ['deck_words']`, `assert [] == ["deck_words ...e A' 2 times"]` -> both twins FAILED (f/red_old.out).
- NEW oracle + OLD population: `test_build_deck_hands_d17_...` FAILED (the population half alone has teeth).
- NEW, `_d17` body emptied: 3 failed (the old d.17 twin + both new).
- NEW, duplicate test `n > 1` -> `n > 2`: both new twins FAILED.
- All 20 rule bodies emptied (AST mutant): "32 failed, 10 passed, 6 skipped in 2.32s" (was 30; +2 new twins) (f/all_emptied.out).

## Re-runs (in the tree)
- tests/reports/test_onepager_deck.py -rs: "42 passed, 6 skipped in 2.24s"; the six SKIPPED are all "LODESTAR 2.5 P: deleted by Pa
  when the deck seam exists" (monkeypatch restores: the seam names stay absent).
- test_record_2_2.py + test_onepager_schedule_tables.py: "37 passed in 10.76s".
- ruff check .: "All checks passed!" exit 0; ruff format --check .: "1817 files already formatted";
  mypy src/: "Success: no issues found in 195 source files".
- Not re-run: test_onepager_page_space.py (untouched by this fix; verifier's "111 passed in 59.54s" stands as testimony).

## Notes
- Builder-return file names (deck_expect takes 3 args etc.) unchanged — verifier's nits left as nits.
- Stub-run numbers are unaffected: a seam without `deck_notes` gives `notes = None` and no key (same as before).
