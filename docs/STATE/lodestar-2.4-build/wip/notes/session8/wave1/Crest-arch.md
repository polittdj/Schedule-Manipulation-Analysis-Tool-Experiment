# Crest-arch notes (lens arch)

- started 05:23Z. Reading plan + briefs.
- scratch copy $S/tree of 89e70076; import proven (prints .../Crest-arch/tree/src/schedule_forensics/__init__.py)
- F1 (W) CONFIRMED: web/onepager.py:510 (POLARIS², "touched by NOBODY") `left_off_notice` dedupes lay.notes against
  `left_off_note(gone)` (no doc). Mutant $S/mutW: left_off_note(gone, True) at reports/onepager.py:3648 + onepager_compare.py:1955
  -> tests/lodestar/test_lodestar_surface_uid.py::test_rows_left_off_a_full_slide_are_a_warning_of_their_own RED:
  "AssertionError: ['left off the slide (the selected tasks do not fit one page; ...' assert not True" (filed as an ASSUMPTION).
  Plan's caller list (plan :123 / W item 3) omits web/onepager.py:510 and web/onepager.LEFT_OFF_LEAD ("cannot hold every row").
- F2 (P1) CONFIRMED probe $S/probes/a1_nojs_dead.py (.out): no-JS Chromium, example list + Excel pair: "/onepager visible dead controls: 5"
  incl `BUTTON data-ls-dismiss "Dismiss"` (lodestar_studio.py:633 icon_button) — P1 names FOUR; its own red test would stay red.
- F3 (V3 gap) probe a2_sched_words.py: mapped schedule Timeline: "'the parsed rows' 2" (_panel :941 "Data grid — the parsed rows");
  not in the plan's V3 table; census types _panel SLIDE_ROWS plain.
- F4 (D) CONFIRMED probe a3_bind.py: unchanged tree "SO_REUSEADDR on first socket 1" and "second bind on the UNCHANGED tree raises
  OSError: 98 Address already in use" -> D's executed bind assertion is green before the fix; D's mutant 3 (allow_reuse_address
  unconditional) survives on Linux (posix -> True == 1). Propose: decide at server_bind time from _reuse_address(os.name) and test with
  monkeypatched server.os.name="nt" -> getsockopt(SO_REUSEADDR)==0.
- F5 (P2/S) READ P2.md:16-36: take-fields and picker forms get no form id / focus-next named; S's queue keys on form id (S.md:25).
- F6 (S) READ tests/lodestar/test_lodestar_schedule_words.py:1797-1803: census pins the script's drop sentence + hits(canon(script))==[];
  census file is W's in G2 while S edits the script; S brief silent.
- F7 (all G1) READ build_lodestar.py:34 OUT=lodestar/LODESTAR.pyz; the common gate rebuilds it in each worktree: D, A, P1 all write it.
- F8 READ web/onepager_actions.py:1194-1203  is the WORKBOOK Notes, not "deck fallback"; also via left_off_notice (F1).
- HELD: a4_select_keys.out: "after 3 ArrowDown: ['keydown:a', 'input:b', 'change:b', ...]"; "select_option: ['input:e', 'change:e']"
  (pointer vs keyboard distinguishable here). P1 item 7 feasible via Words.source (reports/onepager.py words()). bounds' _map sends lane+
  include from unmapped (several parts -> label held; by reading). Launch page loads only same-origin relative assets (D's GET rule ok).
- NOT reached: Z brief, A1 prototype vs bounds (UNVERIFIED), SSI picker, sizes.
- done 05:28Z
- (F8 fix: the function name lost above is _left_off_notes)
