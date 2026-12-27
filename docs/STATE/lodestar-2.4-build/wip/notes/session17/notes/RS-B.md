# RS-B — lane RS builder (R-160), session 17, lead A183. Model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
T = $B/wt/RS (detached at 16e742d). Started 2026-12-12 13:22Z (date -u).
## Status
- 13:22Z read _COMMON-S17, _COMMON-S16, STAGE-RULES, A181, A182, A183, lanes/RS.md. Mapping seams next.
## QC-3 (between 13:22Z and 13:45Z) — premises, each attacked by an executed check on the UNCHANGED T (16e742d)
- P1 THE HOLE IS RED ON T (re-measured; CONV-DESIGN M4 is testimony). Pre-C' archive = `git show f258dcdc:lodestar/LODESTAR.pyz`
  (sha256 da5aeb8b…, = M4's). probe `scratch/RS-B/probe/old_export.py` (python3.10 -I, archive on sys.path, its own HTTP
  driver) on the committed twin's conversion (tests/fixtures/golden/ssi_uid152/Large_Test_File.mspdi.xml.gz = the vendored
  converter's XML of 00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp; mapped Text29 / Flag18): preC timeline 9 done parts, compare
  CURRENT 9 / PRIOR 9; decks 9 "Done part" shapes. July route = T's tracked archive (head.pyz d232942e…) on the same XML with
  every TimephasedData removed: 9 / 9 / 9. Control (head.pyz, TPD kept): 5. All 18 exports (3 variants x timeline/compare x
  pptx/pdf/xlsx) restored on T through the real routes (`probe/restore_on_t.py`, schedule_page.Server): drawn doc 9 (preC,
  july) / 5 (head) done parts, schedule None, notices only ['today'] / ['matching','today'], NO sentence -> HOLE RED, all doors.
  (.mpp itself not converted for preC: the XML IS the vendored converter's output of it; the pre-C' bridge was not exercised.)
- P2 "a restored doc is told by doc.schedule is None" — HOLDS ONLY WITH THE DIGEST: a doc let go past MAX_HELD also has
  schedule None but KEEPS schedule_digest (lodestar_schedule.bound; not_held() already tells the three states apart by it).
  Measured on the registry states (`probe/states.py`): t-let-go / c-let-go held=False dig=True; t-restored / c-restored /
  c-rebuilt held=False dig=False. A live document is made only by lodestar_schedule.document (2 callers in lodestar_actions,
  digest = intake's sha256 of the upload, never ""). So restored := schedule None AND digest "" — NO new field, no type a writer
  reads changes; nothing in the restore path is touched.
- P3 "a record without done parts exists and must say nothing": the deck that LOST its record (shapes rebuild) carries no done
  part (onepager_actions._payload_from_deck writes percent + shape only); an Excel list never has one; and NONE of the 31
  registry states carries a done part (probe/states.py: dp=0 everywhere) -> no census pin moves.
- P4 "only the CURRENT's done parts are drawn on Compare" (onepager_compare current_part / current_done_part: grep, the prior's
  done_part is read nowhere on Compare) -> on Compare the sentence follows the CURRENT slot's document (Swap moves it). A
  PRIOR-only restored record (CURRENT re-loaded from its file) draws LODESTAR's own reading: the sentence ("The shading on these
  bars comes from the file you restored") would be FALSE there. READING for the lead (not a STOP): "each of Compare's two slots"
  = a restored document in EITHER slot shows it as soon as it is the one whose shading is drawn (after Swap). Tested both ways.
- P5 "page-only": notices reach the page HTML and studio_state["notices"] (the page's own state, as `_unshaded_notices` does);
  NOT `layout` / `pages` (layout_json / compare_json = "the page's JSON block" in CONV's D4/T11), not exports, record, doc.notes.
- P6 all restore doors go through ONE action (lodestar_actions.perform upload kind=restore -> onepager_actions.restore_export),
  the form route (303) and the scripted route (Accept: application/json -> _studio state) alike.
## Build (before 13:45Z)
- RED FIRST: new tests/lodestar/test_lodestar_restored_shading.py on the UNCHANGED src:
  `PYTHONPATH=T/src:T/tests:T/tests/lodestar python -u -m pytest tests/lodestar/test_lodestar_restored_shading.py -q -p no:cacheprovider`
  -> "31 failed, 16 passed" — every failure AT a sentence assert (lines 195/196 x12 each = every door x route x mode x record,
  223 july twin x2, 238 reload x2, 264 compare-swap, 378 page-only x2); the done-part equality asserts before them PASSED (the
  hole: shading restored, nothing said). The 16 green are the negative tests (their teeth: mutants below).
- BUILT in web/lodestar_studio.py ONLY: `RESTORED_SHADING` (R-160's words, one source), `restored_shading(doc)` (schedule None
  AND digest "" AND a done part), `_restored_notices` (the drawn doc: Timeline's / Compare's CURRENT), one call in page_model.
  No change to the restore path, the record, any type. GREEN: "47 passed".
- (before 13:45Z) added `test_the_rule_reads_the_document_alone` (the predicate on hand-replaced docs: held+no digest, let go, restored,
  restored without done part) — needed: M1 (the `schedule is None` clause removed) SURVIVED the route tests (a live doc always
  carries its upload's sha256, so the clause is redundant through every route); kept as a belt, now pinned. Red on unchanged T
  (no `restored_shading`: AttributeError), green after. File: 48 passed.
## Mutants (copies under scratch/RS-B/mut/, probe/mutants.py; each removed after its run) — EVERY ONE RED BY NAME
  M1 schedule clause removed: 1 failed (test_the_rule_reads_the_document_alone)
  M1b both "restored" clauses removed (= the sentence on a NON-restored doc): 10 failed (read_from_its_file, let_go, reload,
     compare_slot, july_twin, rule)
  M2a Compare branch dropped (missing on Compare's doors): 16 failed (every_door[*compare*], july[compare], reload, page-only, compare_slot)
  M2b scripted state drops it: 31 failed (every_door scripted + _said_on_page's state==page check)
  M2c no-script page drops it (state keeps it): 31 failed (every_door no-script ...)
  M3a sentence put into the layout JSON: 2 failed (test_the_sentence_never_leaves_the_page[timeline/compare])
  M3b sentence put into the restored doc's notes (-> record, workbook Notes): 41 failed incl. never_leaves_the_page
  M4 done-part clause removed (shown for a record with none): 12 failed (excel lists, deck without record, registry states, rule)
  M5 a session flag set by restore (survives reading the file again): 10 failed (reload test, read_from_file, let_go, ...)
  M6 digest clause removed (a let-go schedule looks restored): 3 failed (let_go[timeline/compare], rule)
  M7 either Compare slot: 2 failed (compare_slot, reload[compare])
## Built archive, 3.10, render (before 13:45Z)
- Archive bytes built from T into scratch ONLY (build_lodestar.build() -> scratch/RS-B/rs.pyz, sha256 f929c320…; the tracked
  pyz untouched: `--check` says stale -> REBUILD NEEDED). `probe/restore_310.py` (python3.10.20 -I): the 18 exports (preC / july /
  head x timeline / compare x pptx / pdf / xlsx) restored -> 303, page 200, done parts 9 / 9 / 5 as written, sentence shown 1 on
  EVERY one. The same probe with head.pyz (16e742d's tracked archive): 18 x shown 0 (red/green on real archives under 3.10).
- RENDERED AND LOOKED (chromium-headless-shell via chrome_kwargs, probe/shot.py): Timeline holding a restored July-class deck of
  the twin, the four views dark / bright / contrast / console: the notice present once, visible, legible in each (A1 caveat, warn
  tone, "SHADING FROM A RESTORED FILE" + R-160's words). shots/notice-*.png.
## Gate (finished 13:45Z) — one file per pytest run (scratch/RS-B/gate1.log)
  restored_shading 48 · stopped_tasks 22 · schedule_page 539 · restore_api 15 · lane_s_marking_doors 100 · lane_s_restore 13 ·
  converter_pin 58 · studio_api 27 · studio_schedule_controls 51 · progress_page 83 · schedule_card 24 · schedule_words 109 ·
  deck_studio 13 · deck_page 3 · page_hygiene 13 · lane_s_card 1 · change_log_complete 6 · surface_uid 26 · launch 5 ·
  server 197 · lane_s_doors 18 · lane_s_fail_closed 86 · schedule_actions 44 · schedule 28 — all passed, 0 failed.
  ruff check: All checks passed · ruff format --check: 2453 already formatted · mypy src/: no issues (195 files) · bandit -q -r src: exit 0.
  No browser file names a function changed (grep page_model / restored_shading / _restored_notices / RESTORED_SHADING /
  _unshaded_notices over tests/: only the new file); progress_browser + studio_browser + pyz run as a check (gate2.log).
  gate2: pyz 2 failed / 34 passed — EXPECTED lockstep reds (REBUILD NEEDED): test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim. progress_browser 45 passed · studio_browser 80 passed.
- TIMES: the section times above were first written from estimate and were WRONG (14:xxZ); corrected at 13:46Z from `date -u`
  (13:45:51Z when the gate finished). Everything in this file happened between 13:22Z and 13:46Z.
## DONE (13:46Z). Files: src/schedule_forensics/web/lodestar_studio.py (+40), tests/lodestar/test_lodestar_restored_shading.py (new,
  48 tests). Pins moved: NONE. REBUILD NEEDED (lodestar_studio.py is an archive member).
## UNVERIFIED / for the lead
- READING (P4): on Compare the sentence follows the CURRENT slot (the bars whose shading is drawn); a restored PRIOR beside a
  CURRENT read from its file says nothing until Swap makes it CURRENT. Said here because R-160 lists "Compare's two slots".
- The .mpp door itself was not driven (no Java conversion in the tests): "reading the file again" is tested with the MSPDI XML
  through the same upload path (`_schedule_loaded`); the .mpp only differs before intake (the bridge).
- The pre-C' records were made by the pre-C' archive from the vendored converter's XML of the twin, not from the .mpp through
  that archive's own bridge. Windows / real PowerPoint: not this lane's change (page only).
- Notice title "Shading from a restored file" is the builder's default (R-160 gave the sentence only) — the operator's at close-out.
- The sentence also shows for a record made by a CORRECT build (head: 5 done parts) — by design (a record carries no build identity).
