# P0 verifier notes (A176 G1)
- tree wt/P0 at cc165f5, 3 untracked files only (deck_oracle 782, deck_population 834, test_onepager_deck 751 lines)
- builder's musthold.out ends at "=== page_space" (no result) -> must re-run.
- import proof: schedule_forensics -> wt/P0/src/schedule_forensics/__init__.py ; reports.deck_oracle -> wt/P0/tests/reports/deck_oracle.py
- MUST-HOLD page_space (builder's run unfinished): re-run by me -> "111 passed in 59.54s" EXIT 0 (scratch/P0/v_page_space.out)
- read all 3 files whole. Candidate findings: d.17 deck_notes half unreachable on dict decks; d.13 'done' one-way; check headline/subtitle wording vs HEAD; extras label format vs D2a.
- deck tests in tree: "40 passed, 6 skipped in 2.41s" (-rs: 6 skips, all the Pa line); same files in scratch/P0/old (cc165f5): "40 passed, 6 skipped in 2.23s"
- harness v/mutate.py (writes mutant deck_oracle into scratch/P0/old, restores): ALL rules emptied "30 failed, 10 passed, 6 skipped" (v/all.out);
  each rule alone -> only its own twins red (v/each.out); M1 11 red incl clean twin + both headline twins; M2 extras-moved twin; M3 two d.12 twins; M4 real "(continued)" twin.
- 2.3 digest: fetched 580e652e into v/r23.git, 2.3's own appended_cases(): "49 cd724160…811c4b" == dp.deck23_digest() "49 cd724160…811c4b"
- NEXT: stub population run (v/stub.py)
- static: d.13 'done' one-way matches HEAD (onepager.py ~3515: entry when any item_done(i) is not None — a status, not a drawn check)
- static: headline at HEAD web/onepager.py:641 "N swimlanes, M milestones and A activities on one slide" fits _HEAD; subtitle counts doc.items (no risks) fits _SUB
- CANDIDATE DEFECT: d.17 deck_notes branch returns early on a Mapping deck; build_deck always converts via deck_json -> never judged; no twin. Probe pending.
- running v/stub.py (background) -> v/stub.out; stubbed test copy at scratch/P0/old/tests/reports/test_onepager_deck_stubbed.py (6 skip lines removed)
- STUB (v/stub.py, monkeypatched seams, 150.4 s for 728): population green 526 red 122; independent old-seam census
  none_off/ge5/no-note 526, none_off/lt5 78, none_off/lt5/note 7, left_off/lt5/note 34, left_off/lt5 3 -> 526 green == the fit cell; task_missing 37 == 34+3; 85 == 78+7.
  The five: one_page_not_tried "label 4.6, not 5.0" + slide_small only (compare-030 also deck_words). deck23 31 red, schedule 25 red; field_not_shown 21; page_fault 4; advisories {}.
- d17probe: dict deck [] vs object ['deck_words'] -> DEFECT D-1 confirmed
- F-1 stub green "old label 14.0 row 83.30"; stub at 5.0 -> "assert 5.0 == 14.0"; census on stub "one page 648 byte-equal 648" red
- gate: ruff exit 0; format "1817 files already formatted"; mypy Success 195; bandit 0; record_2_2 22 passed; schedule_tables 15 passed
- skip guard red (xfail mark / skip in twin); digest guard red ('63411654…' vs '4e5f2b5e…'); restored
- scratch worktree removed. DONE -> RETURN written (FIX-NEEDED, D-1)
