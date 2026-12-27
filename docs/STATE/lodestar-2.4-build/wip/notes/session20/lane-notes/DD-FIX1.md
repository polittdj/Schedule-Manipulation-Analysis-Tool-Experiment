# DD-FIX1 notes (Sonnet 5.5, session 20, lead A186). Started 2026-12-17 21:35Z (date -u).
Brief: S19-ROUND2.md "DD-FIX1": tests only; STOP on any src change. T = $B/wt/DD (f197e16 + DD build, staged).
Read: S19-ROUND2, LEAD-RULINGS-A185, DD-V1(.md/-RETURN/-planmode), DD-B-RETURN, DD-BUILD, the witness module, the src diff.
LOST in the container move: DD-V1's $S/runs/FINDINGS.md (its 2 TEXT + 5 NOTE texts) and its probes/mutant scripts: re-derived.

## What I did (tests only; src/docs/README untouched)
- T = $B/wt/DD. `git diff` (worktree vs index) = ONE file, tests/lodestar/test_lodestar_status_date.py (+513 / -2). The -2 are
  `_Srv.__init__`'s signature and its `LodestarServer(0, self.st, CLOCK)` line (now `clock: dt.date = CLOCK`, default unchanged):
  no assert deleted or changed (staged module vs worktree: the only `<` lines are those two). `git diff --cached f197e16 --
  src docs lodestar` sha256 4142e372... unchanged by me; worktree-vs-index diff of src/docs/lodestar = 0 lines.
- 18 new test functions (20 cases) in one new section "DD-FIX1" at the module's end. Module on T (3.13): `60 passed in 187.01s`
  (40 old + 20 new); the 20 new alone `20 passed in 107.91s`. ruff check . clean; ruff format --check . "2504 files already formatted".
- Mutants: $B/scratch/DD-FIX1/mutants.py (ONE change each, in a COPY under $B/mut/DD-FIX1/<name>, each `old` text asserted to occur
  exactly once; IMPORT path printed in every run: CHAIN1/2/4.txt under $B/runs/DD-FIX1/). I re-derived every mutant from DD-V1's
  one-line descriptions (its probes were lost): V40 / V41 are MY readings of "launch tile basis" / "W1u's CURRENT-vs-this".

## Red BY NAME on each mutant (final test file; chain4) — and which OLD tests also saw it (chain2, `-k "not <new>" -x`)
| mutant (the one change) | new witness (red) | old 40 |
|---|---|---|
| V4 `_get` Compare EXPORT routes at the Timeline's date | test_a_compare_export_draws_the_current_schedules_status_date[pptx], [pdf]; ..._draws_the_computers_date_when_the_current_has_no_status_date | `40 passed` (DD-V1, inherited) |
| V8 `_record`: Title names status under a TYPED date | test_a_typed_date_leaves_the_title_with_no_status_date_as_the_record_has_none[timeline], [compare] | survived (DD-V1) |
| V19 `_preview` Compare decided from the Timeline's doc | test_a_preview_decides_each_pages_date_from_that_pages_document | survived (DD-V1) |
| V24 `_payload_from_deck` Title status read into every slot | test_a_compare_deck_without_its_record_gives_the_status_date_to_the_current_slot_only | survived (DD-V1) |
| V2 `status_unrecorded` loses the digest conjunct | test_status_unrecorded_is_true_only_for_a_restored_derived_list_without_a_status_date + test_a_schedule_the_log_let_go_is_not_called_a_restored_file | survived (DD-V1) |
| V2b-derived / -status / -schedule (each other conjunct dropped) | the predicate test (1 red each) | not run before |
| V11 `_cleared_words` third branch dropped | test_clearing_on_a_page_without_a_status_date_says_it_follows_the_others | survived |
| V12 W7c dropped | test_swap_to_a_current_without_a_status_date_says_the_computers_date | survived |
| V12b "did not move" guard dropped | test_swap_says_nothing_of_the_date_when_it_did_not_move | survived |
| V16 W3 label always "Computer's date" | test_the_data_date_control_names_what_clearing_returns_to | survived |
| V13 W6 `c < p` -> `c <= p` | test_the_reversed_roles_alert_needs_a_strictly_earlier_current_with_both_dates | survived |
| V10 W8 said under a typed record | test_a_typed_export_restored_says_the_data_date_it_carries_not_the_status_date_words | survived |
| V36 `status_date` field compare=False | test_two_documents_that_differ_only_in_their_status_date_are_not_equal | survived |
| V3a / V3b `page_doc` spellings dropped | test_page_doc_reads_every_spelling_of_the_compare_page | not run before |
| V40a (`any`->`all`), V40c (`all(basis)` dropped), V40e (wording) | test_the_launch_tile_says_file_status_date_only_when_every_page_has_one (V40e also the old test_the_launch_tile_names_each_pages_date) | V40e, V40d, V40h red in OLD test_the_launch_tile_names_each_pages_date |
| V40f (basis taken from "timeline" for both), V40g (Compare "held" = PRIOR present), V40i (Timeline always "held"), V40h | same new launch test (the three sub-cases: Compare alone / PRIOR alone / CURRENT alone with an Excel Timeline; clock == status date) | V40f and V40g SURVIVE the old 40 (`40 passed`); V40h red old |
| V41a (basis_words flag swapped), V41e (basis_words ignores `compare`), V41f / V41g (call-site flag flipped) | test_the_takeaway_names_whose_status_date_a_restored_file_does_not_record | V41e SURVIVES the old 40 (`40 passed`); V41f, V41g red in old; V41a not run old |
| V41b (W4u words flipped), V41c (basis_words `whose` flipped), V41d (W4 words flipped) | (not new: red in OLD tests, listed) | V41b: test_a_typed_restore_cleared_says_why_it_is_the_computers_date; V41c: test_the_timeline_starts_at_the_files_status_date; V41d: test_a_typed_date_wins_on_the_timeline_over_the_status_date_and_the_clock |

## EQUIVALENT (printed reason)
- V4 on the Excel export: the Compare workbook DRAWS no data date. BUILD vs V4, inflated bytes: xlsx md5 1e1bcaa44034f5890bcf570f38291a1d on
  BOTH (pptx 4258...->c4c9..., pdf 7fa0...->cd78... differ). Its only date is the record's "current status date" cell, taken from the
  document. Pinned by test_the_compare_excel_export_names_the_current_status_date_only_in_its_record (green on V4 by design: it states
  the equivalence, it does not witness V4).
- V2b-none (`doc is not None` dropped): `getattr(None, "derived", "")` is "" so `bool("")` already makes the conjunction False for None:
  both new tests `2 passed` on the mutant; `status_unrecorded(None) is False` is pinned.
- V2b-status through the PAGE doors: `data_date_basis` tests `page_status_date == today` first, `_cleared_words` / `_swapped_words` test the
  date first: unreachable through a door; it IS red at the predicate (the truth-table test), as are V2b-schedule (state unreachable: a held
  schedule always has its digest) — both pinned where they can be seen, stated as such in the test.
- V1 (basis `== today` -> `is not None`): NOT re-run here; DD-V1's reasoning stands (equivalent through every door). UNVERIFIED by me.

## Other
- E8 (DD-V1 TEXT, reproduced): restoring a nothing-typed Excel-list export while Compare holds status-bearing schedules prints
  `...each page draws its schedule's status date (this page: the computer's date), or the computer's date. Marking CUI applied to both pages.`
  The words are src (reports/session_payload.py:1344-1347): NOT changed (brief: STOP on src) -> lead.
- DD-V1's $S/runs/FINDINGS.md (its 2 TEXT + 5 NOTES) did not survive the container move: only E8 is recoverable from DD-V1.md. I re-read the
  README/DESIGN-SYSTEM/lodestar_studio.js sentences about "computer's date": the rest are true for LODESTAR (the POLARIS² pages' "(the computer's
  date unless you set one)" in onepager.py:909 / onepager_compare.py:1025 are true there: POLARIS² lists never carry a status date).
- The F4 census instrument $B/dd/instr/census_dd.py (DD-B: "for the lead to commit as *.py.txt") is in NEITHER $B/dd/instr, NEITHER
  session19/dd-instr nor DD-build-on-f197e16.patch (grep "census_dd" over the box: none). The NUMBERS line's instrument is LOST; DD-V2 / the ADR
  cannot re-run "the committed census" — it must be re-written from census.py.txt + DD-B.md's description.
