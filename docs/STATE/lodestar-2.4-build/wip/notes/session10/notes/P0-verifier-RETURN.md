# P0 verifier — RETURN (A176, G1, sub-stage P0). VERDICT: FIX-NEEDED (one defect; small)

Tree: $B/wt/P0, detached at cc165f5. `git status --porcelain`: only the three new files (`??`). No src change, no rebuild needed.
I made no edit to the tree. Import proved: `schedule_forensics` -> wt/P0/src/schedule_forensics/__init__.py; `reports.deck_oracle` -> wt/P0/tests/reports/deck_oracle.py.
Every line below was printed by a run I made. Outputs are in $B/scratch/P0/v/ and $B/scratch/P0/v_*.out.

## DEFECT (FIX-NEEDED)
D-1. d.17's `deck_notes` half can never fire on the population, and no twin covers it.
- Where: deck_oracle.py:671-673 (`if reader is None or isinstance(d.deck, Mapping): return`). deck_population.py:827-833 (`build_deck` turns every deck into a dict with `deck_json`, a name PLAN-R fixes).
- Evidence (v/d17probe.py, with `deck_notes` patched to repeat a note):
  - the dict deck that `build_deck` hands over: `[]`
  - the same deck as an object: `['deck_words']`
  - `build_deck converts with deck_json: True`
- Effect: the brief's d.17 clause "`deck_notes(deck)` holds each page note once" is never checked. P-PLAN (d)'s mutant "a note twice in deck_notes" has no twin.
- Fix: in `build_deck`, judge `deck_notes` on the Deck object before converting it (for example, carry the notes in the expect, or pass the object too). Then add a twin that goes red by name.

## Re-runs (in the tree)
- tests/reports/test_onepager_deck.py, with -rs: "40 passed, 6 skipped in 2.41s". The six SKIPPED lines are all "LODESTAR 2.5 P: deleted by Pa when the deck seam exists".
- The same three files in a scratch worktree at cc165f5: "40 passed, 6 skipped in 2.23s".
- MUST HOLD:
  - test_onepager_page_space.py: "111 passed in 59.54s". The builder had left this UNVERIFIED; it is now verified.
  - test_record_2_2.py: "22 passed in 2.93s" (the tripwire).
  - test_onepager_schedule_tables.py: "15 passed in 9.26s".
- Gate:
  - ruff check .: "All checks passed!" (exit 0)
  - ruff format --check .: "1817 files already formatted"
  - mypy src/: "Success: no issues found in 195 source files"
  - bandit: exit 0

## Red first and mutants (v/mutate.py writes a mutant deck_oracle into the scratch worktree, then restores it)
- Every rule body emptied: "30 failed, 10 passed, 6 skipped". All 30 rule twins went red.
- Each of the 20 rule functions emptied alone: only that rule's own twins went red (v/each.out). Example: `_d12` gave 4 red, all d.12 twins.
- The brief's 4 mutants, written by me independently:
  - M1, d.16 counts a risk as a milestone: 11 red, including the clean twin and both headline_count twins.
  - M2, d.14 matches the extras anywhere on the page: `test_extras_moved_to_another_items_label_are_field_not_shown` red.
  - M3, d.12 judges K = 1 by len(pages) alone: `test_a_one_page_deck_that_is_not_its_old_layout…` and `test_one_of_the_five_left_at_four_point_six…` red.
  - M4, d.8 judges a continuation by its suffix: `test_a_real_swimlane_named_continued_on_page_one_is_not_a_continuation` red.
- The rulings add no mutant for P0. The new mutants in L-1 and L-15 belong to D2a's src.
- Skip-line guard:
  - an xfail mark on a twin: "1 failed";
  - the skip line put inside a twin: "1 failed".
- Digest guard: one vocabulary word changed in page_space_population ("Avionics"): `'63411654…' == '4e5f2b5e…'` red. Restored afterwards; `git status` was clean.
- 2.3's cases: I fetched 580e652e into a bare repo of my own and ran 2.3's own `appended_cases()`. It gave "49 cd724160…811c4b". `dp.deck23_digest()` gives "49 cd724160…811c4b". They are equal.

## Stub run (v/stub.py: old seam wrapped as a one-page deck; monkeypatched, src untouched). NUMBERS, for the lead's model
- 150.4 s for 728 cases: 648 population + 49 from 2.3 + 31 schedule.
- Population: 526 green, 122 red. An independent count from the old layouts alone:
  - nothing left off, label ≥ 5.0, no note: 526 (exactly the green set)
  - nothing left off, label < 5.0: 78
  - nothing left off, label < 5.0, with a note: 7
  - rows left off, with a note: 34
  - rows left off, no note: 3
- So task_missing appears on 37 cases (34 + 3), and 85 more (78 + 7) are red.
- The five AT_THE_FLOOR cases are red only on `one_page_not_tried [page 1] label 4.6, not 5.0` plus slide_small. compare-030 is also red on deck_words.
- Cases red per kind: one_page_not_tried 161, slide_small 161, deck_words 151, left_off_on_deck 53, task_missing 46, legend_not_page 45, field_not_shown 21, page_fault 4. Advisories: {}.
- 2.3's cases: 31 red. Schedule cases: 25 red.
- F-1 on the stub: green, printing "five tasks: old label 14.0 row 83.30".
- F-1's teeth: a stub that lands its pages at 5.0 gives "assert 5.0 == 14.0" (red).
- Census test on the stub: "one page 648 byte-equal 648 five [the five]", red as it should be.

## Brief items checked
- KINDS and ADVISORY_KINDS are exactly as the brief lists them.
- The 20 `_dNN` functions are named and ordered as the brief says.
- DeckExpect's fields are in the brief's order.
- The families are right: 648 + getattr D2b + 49 + 31 (27 timeline + 3 compare + the measured case).
- The writer escapes, and its red twin through `_ext` raises "not well-formed".
- The sentinel is in Text8, which is never selected. The marks are in a selected field and in a swimlane name.
- The extras labels equal the reader's `extra_fields` labels, in selection order (probe: `Notes (Text7)` … `Phase (Text2)`).
- HEAD's headline matches `_HEAD` (web/onepager.py:641). HEAD's subtitle counts `doc.items`, without risks, which matches `_SUB`.
- d.13 judges 'done' one way only. That is HEAD's behaviour (onepager.py ~3515: the entry is drawn when any item has a status).

## Nits (not blocking)
- `AT_THE_FLOOR` is not used to match cases; prefixes are (deck_population.py:804). The two agree today: the test pins each full ident.
- `deck_expect(dc, st, old)` takes three arguments; the brief wrote `(case, st)`.
- The d.11 twin halves the floor pitch instead of freeing page height. The effect is the same.
- d.14 does not go red on a REMOVED row that carries extras (one of P-PLAN's table mutants). The brief's amended rule only exempts such rows, so this is a finding, not a defect.
- The FIRST_648 digest would also go red if D2b APPENDED cases to `timeline_cases()`, because the compare cases would shift. The brief routes D2b to `schedule_cases()`, so this is a note only.

## UNVERIFIED
- That the five fit one page at 5.0 pt. There is no deck seam to check it.
- The cross-page rules (split_order, continued_mark, link_wrong) have not run against a real paginating seam; only the twins exercise them.

Scratch worktree removed (`git worktree list` shows only M, D2a, D2t, P0).
