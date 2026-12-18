# P0 builder notes (A176 G1)
- started 2026-12-06; worktree $B/wt/P0 at cc165f5
## done
## in progress
- reading briefs
## QC-3 (executed on the unchanged worktree, cc165f5)
- import: PYTHONPATH=$W/src:$W/tests python -c "import schedule_forensics as s; print(s.__file__)" -> .../wt/P0/src/schedule_forensics/__init__.py
- anchors by name: probes/anchors.py -> every IN anchor present; Deck/DECK_FLOOR/deck_json/deck_lanes/deck_notes/onepager_deck/onepager_compare_deck ABSENT (expected)
- old-seam census probes/old_census.py: "cases 648 seconds 54.5 F2 fit-at-5.0 nothing-off no-chip-note 526"; "left_off 37 label<5.0 122"; fit Timeline 274 / Compare 252
- AT_THE_FLOOR (printed): timeline-228-long-lanes+dense+long-tasks+risks, compare-030-long-lanes+dense+risks,
  compare-066-long-lanes+dense+long-tasks, compare-084-long-lanes+dense+renames+reordered, compare-282-long-lanes+dense+full-span+renames
  (each old label 4.6, left_off 0, no chip note). NOTE compare-030's old row_h is 6.87 (< 7.0).
  That they fit ONE page at 5.0 pt is JUDGE-P j1b testimony (no deck seam here to re-run): UNVERIFIED by P0.
- "fit but row_h<7" -> [] : every one of the 526 has row_h >= 7.0, so slide_small is green on them.
- 2.3 instruments fetched read-only into scratch/P0/r23/ (bare repo scratch/P0/r23.git, FETCH_HEAD 580e652e)
- 2.3's 49 deck cases: ran 2.3's OWN page_space_population (scratch/P0/r23t, HEAD src) -> "appended 49",
  digest cd724160c5ca7a5d60b736bb7fa94f2940a2d9cc977c2eadecd613265e811c4b over repr((ident,kind,traits,today,files,rows,prior,risks,links,link_pairs))
  (probes/r23_digest.py) — the oracle for my re-typing.
- product facts read (probes/shape.py): Placed.start/finish ISO; risk Placed.name == register name, kind "risk";
  legend kinds activity/milestone/done/today/risk-<p>/link/lane; chip colour == Lane.color == li % 10; Lane.index == li;
  link note wording `logic link “P” → “S” (FS) is not drawn — “S” <reason>.`
- DESIGN CHOICES: schedule writer fields = Text1 lane, Text2..Text7 selectable extras, Text8 UNSELECTED (sentinel), Flag1 include;
  label typed "<alias> (<FieldName>)" (as test_onepager_schedule_tables' PHASE_LABEL "Phase (Text2)").
  d.13 'done' judged ONE-WAY (a done check drawn -> entry present): HEAD draws the entry whenever a status column is read.
## done (files in wt/P0)
- tests/reports/deck_oracle.py written (KINDS 21, ADVISORY room_left/slide_minimal, judge/judge_all/advisories/by_kind); ruff clean
- tests/reports/deck_population.py written: deck_cases() = 648 population + d2b(getattr, 0 today) + 49 deck23 + 31 schedule = 728
  * deck23_digest() == 2.3's own: cd724160c5ca7a5d60b736bb7fa94f2940a2d9cc977c2eadecd613265e811c4b (re-typing faithful)
  * rows_digest(first 648) = 4e5f2b5e4a59b00fb64d94d2e6168bc10171a30c034295f1842569982738b661 (taken at cc165f5)
  * schedule family through OLD seam (probes/sched_old.py): all read; measured-54-in-6 -> left_off 0 label 5.0 row 7.06 (fits at 5.0 on HEAD)
    300-task schedules draw 3.4-4.2 pt (paginate); total 3.2 s
- STUB copy scratch/P0/stub (cp -r src tests pyproject): Deck/deck_json appended to reports/onepager.py, onepager_deck /
  onepager_compare_deck = old layout wrapped as a one-page deck. Import proven: stub/src/schedule_forensics/__init__.py
## in progress
- stub run (probes/stub_run.py -> scratch/P0/stub_run.json/.out), background; then calibrate oracle; then test_onepager_deck.py

## stub run (2026-12-06) — probes/stub_run.py, 728 cases, "seconds 126.3 cases 728"
- first pass: green 547 of 728. On the 526 FIT cases: only 3 red, all link_wrong — oracle bug:
  d.15 keyed drawn links by (pred,succ) only; a Link IS (pred,succ,kind) (onepager_links.Link);
  two types on one pair were counted as "drawn on [0,0]". FIXED: keyed by (pred,succ,kind).
- other reds are all on non-fit cases (L=left_off, S=label<5, C=chip note) or extras:
  field_not_shown on 21 schedule cases with extras = expected (brief: D2a builds extras in G1);
  page_fault on 4 deck23 cases (A26-limits-widest off_slide legend, A28-years-44 text_on_text):
  the old seam's faults on 2.3's own cases - expected red until the deck lands.
## test_onepager_deck.py written; first run: 3 test bugs fixed (t1 edit was a no-op; twin stripped
  the real "(continued)" name off page-1 items; SKIP_LINE constant was itself a skip line) ->
  "40 passed, 6 skipped in 2.38s"

## red-first (scratch copies, printed lines in scratch/P0/*.out)
- red0 (all 20 rule bodies -> return): "30 failed, 10 passed, 6 skipped" — every rule-mutation twin red.
- red1 (one rule emptied at a time, 20 runs): each rule -> exactly its own twin tests red (red1.out).
- mutants.out: M1 d.16 risk-as-milestone -> 11 red incl. clean twin + both headline_count twins;
  M2 d.14 anywhere-in-page -> test_extras_moved_to_another_items_label_are_field_not_shown;
  M3 d.12 len(pages) alone -> five@4.6 + one_page_deck_not_old_layout; M4 d.8 by suffix ->
  test_a_real_swimlane_named_continued_on_page_one_is_not_a_continuation.
- stub, skip lines removed (stub_tests.out, 237.5 s): timeline 50/324 red, compare 72/324 red ->
  122 red, 526 green; deck23 31/49 red; schedule 25/31 red (21 = extras, D2a; others <5pt);
  census "one page 648 byte-equal 648 five [...]" -> red as expected on the stub.
- F-1 green on stub: "five tasks: old label 14.0 row 83.30"; red on stubF1 (all pages 5.0): "assert 5.0 == 14.0".
- digest: seed of timeline case 100 changed -> red "9122359d... == 4e5f2b5e..." (digest_red.out).
- skip-line guard: green with all 6 deleted (stub); red on another reason / an xfail mark / the line in a twin.
- F-1 test bug fixed (day 34 out of range: dates now T0 + 7n).
- guard redesigned: Pa only DELETES lines, so owners must be a subset (not == the six).
## gate: ruff check . exit 0; format 3 files clean; mypy "Success: no issues found in 195 source files"; bandit exit 0
## final: "40 passed, 6 skipped in 2.12s" (six SKIPPED lines printed with -rs)
