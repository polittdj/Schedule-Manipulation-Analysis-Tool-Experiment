# DD-FIX2 RETURN (Opus 5.5, session 20, lead A186, ruling R-189): 2026-12-17 23:33Z to 2026-12-18 00:03Z (`date -u`)
T = $B/wt/DD (f197e16 + DD build + DD-FIX1's tests, uncommitted). Notes: $B/notes/DD-FIX2.md. Logs: $B/runs/DD-FIX2/.
Nothing committed or pushed. LODESTAR.pyz and the installers were NOT rebuilt in T (REBUILD NEEDED).

STATUS: DONE. (1) E8's words are changed as ruled. (2) The census instrument is re-written, and DD-B's NUMBERS line
reproduces EXACTLY on both trees. No PRODUCT finding, no STOP, and no behaviour change beyond the words.

## (1) E8: the W8 sentence's words (reports/session_payload.py, the `status_said` block)
- Diff in src: 1 comment line added, and 2 string lines replaced (see $B/runs/DD-FIX2/my_src.diff). Nothing else
  changed: no decision, no order, no other sentence. The new text is
  `" No data date was set in the export: each page draws its schedule's status date, or the computer's date when its schedule has none (this page: {this})."`
  Here `this` is the ISO date, or "the computer's date", exactly as before.
- Witness, written FIRST: `test_the_restore_sentence_states_the_rule_then_this_pages_date[status date present|status date absent]`.
  Both cases restore a nothing-typed Timeline pptx into a session that holds the LTF/LTF2 pair.
  - It asserts the whole ending: rule, then "(this page: …).", then " Marking CUI applied to both pages.".
  - It asserts the count of "the computer's date" (1 or 2).
  - It asserts the resulting dataDate.
- RED on T's old words, both cases ($B/runs/DD-FIX2/w_red.log, w_red_present.log): `2 failed, 60 deselected`.
  - Absent: `AssertionError: Restored the Timeline slide from list.xlsx: 2 item(s). No data date was set in the export: each page draws its schedule's status date (this page: the computer's date), or the computer's date. Marking CUI applied to both pages.`
  - Present: `… (this page: 2025-02-07), or the computer's date. Marking CUI applied to both pages.`
- GREEN after: the whole module on T (3.13) gives `62 passed in 192.70s` (60 + 2 new).
- MUTANT: a copy with the old words put back ($B/mut/DD-FIX2/e8; its src equals T's pre-fix src except for my comment
  line). Result: `6 failed, 1 passed`, each red BY NAME:
  - the E8 witness ×2;
  - test_a_restored_compare_swapped_says_the_restored_file_does_not_record_it[pptx|pdf|xlsx];
  - test_the_restore_sentence_keeps_lane_s_marking_words.
  - The 1 pass is V10's negative assert ("No data date was set" absent when a date was typed). It does not depend on
    the wording.
- RE-PINS (LEAD NOTES). The old line is kept as a comment with "RE-PINNED BY NAME (R-189 E8, the W8 words)". No assert
  was deleted, and each new pin is the same check or stricter.
  - L1: test_a_restored_compare_swapped_says_the_restored_file_does_not_record_it[pptx|pdf|xlsx]. Old:
    `f"each page draws its schedule's status date (this page: {LTF2_SD})" in msg`. New: the full rule + `(this page: {LTF2_SD}).` in msg.
  - L2: test_the_restore_sentence_keeps_lane_s_marking_words (cell b). Old endswith:
    `"No data date … status date " f"(this page: {LTF_SD}), or the computer's date. {KEPT_CUI}"`. New endswith: the full
    new sentence + ` {KEPT_CUI}`.
  - L3: the same test (cell c). Old endswith: `f"(this page: {LTF_SD}), or the computer's date. Marking Unclassified applied to both pages."`.
    New: `"when its schedule has none (this page: {LTF_SD}). Marking Unclassified applied to both pages."`.
- Test diff: $B/runs/DD-FIX2/my_test.diff. It removes 5 lines, all 5 kept as comments, and adds 49.
- SWEEP for the old sentence (grep "each page draws" / "or the computer's date." / "No data date was set" over src,
  tests, lodestar/README.md, docs/*.md and static JS): the only hits are session_payload.py and the witness module.
  - README, DESIGN-SYSTEM and the JS do not carry it.
  - Historical records under docs/STATE/lodestar-2.4-build/wip/notes/session15 and session18 (DESIGN-DD-v2/v3,
    ATTACK-DD2, the DD-v2 and DD-v3 patches) quote the old words. They are records, so I left them as they are (NOTE).
- GATE in T:
  - ruff check . gives "All checks passed!"; ruff format --check . gives "2504 files already formatted".
  - mypy src/ (strict) under 2.3.1 AND 2.5.0 (isolated venv $B/mut/DD-FIX2/mypy25) gives "Success: no issues found in
    195 source files".
  - bandit -q -r src exits 0.
  - Every test file that names session_payload, one pytest per file ($B/runs/DD-FIX2/gate/SUMMARY.txt): 21 modules green.
    - The lodestar modules: join_restore_marking 12, lane_s_dates 39, lane_s_fail_closed 86, lane_s_marking 16,
      lane_s_restore 13, restore_api 15, restored_shading 57, schedule_words 109, stopped_tasks 22, surface_uid 26.
    - The reports modules: deck_exports 30, deck_render 10, progress_layout 109, review_2_2 137, libreoffice_interop 21,
      record_2_2 22, session_payload 18, done_part 62, payload_schedule 94, payload_uid 41.
    - test_lodestar_pyz.py gives `2 failed, 34 passed`, the lockstep pair ("LODESTAR.pyz is not byte-identical to a
      fresh build … members that differ: …server.py, …onepager.py, …"). That is REBUILD NEEDED, as on the DD build.

## (2) The census instrument (R-180 F4), re-written
- Saved files: $B/dd/instr/census_dd.py and census_dd.py.txt (byte-identical), census_dd-T.txt and census_dd-pristine.txt.
- Sources: census.py.txt (+ census_hard / census_one), DD-B.md and DD-B-RETURN.md.
- The clock is PINNED: `CLOCK = dt.date(2026, 12, 12)`, with no knob.
- The docstring defines K, shaded, named and SAME:
  - shaded = the placed items, summed over EVERY page of the deck, whose `done_x` is not None. A key placed on two pages
    counts twice. This is not page_model's 8,688.
  - named = `unshaded_named(doc, every placed key)`.
- The population is read WHOLE: git ls-files *.xml / *.xml.gz / *.mpp. An XML file counts when ElementTree parses all of
  its bytes and the root is the MSPDI Project.
- The output is deterministic:
  - stdout has the IMPORT line, the POPULATION line, the per-file lines, TOTAL (fixed key order; stamps sorted by count,
    then name) and a DIGEST over the per-file lines with doc.status_date cut;
  - ELAPSED goes to stderr only.
- Runs (the code tree via PYTHONPATH; fixtures from T's index, unchanged since f197e16):
  - T (23:43Z, 305 s): `TOTAL DD-build-T {'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67, 'differ': 0, 'shaded_clock': 10375, 'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves': [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp', 2, 1), ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)], 'refused': [], 'stamps': {'17:00': 64, 'none': 5, '07:00': 2, '08:00': 1}}`
    with `DIGEST … 3b43c04825fb61176b97fc70f812f23c0547601d2be023b2f7d5f1785352f2ef over 72 per-file lines`.
  - Pristine f197e16 (a `git archive f197e16 src tools` copy with no seam, so the status date is TYPED; re-run ALONE
    23:50Z, 290 s): the same TOTAL dict under the label pristine-f197e16-typed. Its DIGEST is the SAME 3b43c048…, so the
    72 per-file lines are identical to T's.
  - REPRODUCES DD-B: I parsed DD-B.md's two recorded TOTAL lines and compared them as dicts with mine. Both labels:
    values equal, same key order, same stamps order. No figure differs.
- CLOCK-PIN TEETH (QC-1). I built an LD_PRELOAD shim that shifts CLOCK_REALTIME by +142,000,000 s: `date.today()` under
  it printed 2031-06-18.
  - The WHOLE T census under the shim, with a private TMPDIR: stdout byte-identical to the real run (diff empty, 276 s).
  - A mutant copy with `CLOCK = dt.date.today()` on the Hard pair: the real run prints K_moves of both files (2 → 1), the
    shim run prints `K_moves: []`. The DIGESTs differ (486118ff… vs 37a1209c…). So the check can fail.
  - The pinned copy on the same pair: real == shim.
- I edited the docstring after the runs (the shim result and a TMPDIR caution). The AST of the code with the docstring
  dropped equals the code the runs used: True.

## FINDINGS
- TEXT E8: FIXED as ruled (words only). Evidence: the red line above, `62 passed`, and mutant `6 failed` by name.
- NOTE (MY INTERFERENCE, for the lead): pristine census run 1 printed
  `00_REFERENCE_INTAKE/mpp/24Hour Calendar.mpp | REFUSED The .mpp converter stopped on 24Hour Calendar.mpp (exit 1, java.io.FileNotFoundE…`
  (read 71, 10350/272).
  - The cause was my two shim processes (23:43:27Z to 23:43:39Z). They ran `mpp_bridge.sweep()` with the shifted clock
    and removed the in-flight `lodestar-mpp-*` folder in the SHARED /tmp.
  - Reproduced in a private TMPDIR: the control sweep printed `SWEEP removed []` and the conversion read. The shim sweep
    printed `SWEEP removed ['…/tmp_priv/lodestar-mpp-85qys4uw']` and the conversion was REFUSED (exit 1,
    java.io.FileNotFoundException).
  - Any other agent's or the lead's .mpp conversion in /tmp during those 12 s may have been refused the same way. If an
    .mpp test went red then, re-run it.
  - Run 1 is kept as $B/runs/DD-FIX2/census_P.run1-interfered.out; the re-run is clean.
- NOTE (pre-existing, not DD): `mpp_bridge.sweep` judges age by the wall clock, so a forward clock jump larger than
  SWEEP_AFTER_S in one LODESTAR process removes another LODESTAR's in-flight conversion (shown above with a synthetic
  +4.5 y jump). It is latent: it needs a real clock jump while two LODESTARs run. Backlog candidate only.
- NOTE: REBUILD NEEDED. session_payload.py is an archive member, so test_lodestar_pyz stays red in T until the lead
  rebuilds.
- NOTE: census_dd.py is not ruff-clean under ruff's DEFAULT config (36 E501, 2 RUF005, 1 I001). It is a notes file
  (*.py.txt), so no gate reads it.
- NOTE: T has `src/**/__pycache__` and `tests/lodestar/__pycache__` folders, and most of them predate my runs (for
  example the status_date pytest pyc is from 21:58Z). Ten more pyc files were written at 23:39:28Z: session_payload
  cpython-313 and nine cpython-310 reports/* files.
  - This was during my serial gate run. The likeliest writer is a test subprocess that builds its own environment; I
    did not identify which.
  - All my own runs set PYTHONDONTWRITEBYTECODE=1.
  - These files are untracked and ignored, and they did not change any measured source.

## UNVERIFIED
- The witness module was not run under Python 3.10.
- The full suite was not run (CI is the judge).
- DD-B's lost census_dd.py text cannot be compared with mine. Its definitions are re-derived from DD-B's description
  ("placed items with done_x on every slide"; "read whole by ElementTree root tag"). The equivalence is shown by the
  NUMBERS only: every TOTAL figure, and 72 of 72 per-file lines T == pristine.
- On pristine, the "typed" geometry is the deck built at today = the status date with `st.onepager_today` left None (as
  census.py does). Whether DD-B set onepager_today is unknown; the numbers agree.
- I did not re-run DD-B's shaded-column teeth probe (one item's done part taken away: (36, 816, 23) → (36, 815, 23)).
- The shim intercepts libc's clock_gettime / gettimeofday / time. A reader that bypasses libc (a raw syscall) would not
  be faked. Java and CPython both go through libc.
