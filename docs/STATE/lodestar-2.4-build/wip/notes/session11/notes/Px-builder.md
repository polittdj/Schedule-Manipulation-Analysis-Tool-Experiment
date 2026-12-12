# Px-builder notes (G3, lead A177) — started 2026-12-07 02:20Z
- worktree $B/wt/Px rev-parse = 524351421257ac1c604c3654e6d44e40ced07a63 (= 52435142), clean.
- scratch $B/scratch/Px-builder/
## Progress
- import proven: PYTHONPATH=wt/Px/src:tests -> .../wt/Px/src/schedule_forensics/__init__.py
- baseline: tests/reports/test_record_2_2.py "22 passed in 2.12s" (HEAD worktree, before edits)
## QC-3 premises (probes in scratch/Px-builder/probes)
- q1_premises.py over all 761 deck cases (unchanged tree): {'K1': 597, 'K>=2': 164, 'pages with on-slide link notes': 33};
  NO deck page has left_off or legend_note; no K=1 page has an "is on slide" note; every continued lane carries the suffix. SURVIVED.
  => deck path writes no left_off_text: at K=1 identical to HEAD's call (left_off_text(page)==[]).
- q2_notes.py: cross-slide note text = `... is not drawn — “<name>” is on slide m.` (onepager_links.route_links :442 +
  onepager.py ON_SLIDE_REASON); filter = endswith("” is on slide m.") for m in 1..K. A link across pages is handed to both
  pages: TWO notes, different text (R-25 (4)).
- R-21 mark: settings["derived"] (the Title's settings record, `_record` writes it only for schedule slots) — `_marked()`.
## PLAN (as built)
- pptx: `_package_deck(slides, product, payload, notes_per_slide)`; `_package` = its K=1 call. Painters `_timeline_slide` /
  `_compare_slide` take `carrying` and `lanes` (bare names by Lane.index) apart from `settings`. New public
  `render_onepager_deck_pptx`, `render_onepager_compare_deck_pptx`, `bare_lane_names(deck)`, `cross_slide_notes(page, K)`.
- pdf: `_timeline_page` / `_compare_page` painters; `render_onepager_deck_pdf`, `render_onepager_compare_deck_pdf`; pages 2..K
  + links annex via annex=; annex heading `LINKS_ANNEX_HEAD = "Logic links between slides"`, marking + source on each.
- actions: six actions on onepager_deck / onepager_compare_deck; `_compare_facts(st, items)` over every page; workbook notes:
  no left-off, + deck_notes(deck)[0] at K>=2; links = concat of page link_notes (== deck_link_notes when no page repeats a note).
- `_from_shapes`: R-21 — held "outside its window" when `schedules` marked; else clause kept.
## DONE (02:35Z)
- pptx.py: _package_deck/_slide_rels/_notes_slide_rels (old _NOTES_OVERRIDES/_NOTES_SLIDE_RELS/_SLIDE_NOTES_RELS removed; K=1
  equality of the two rels checked True True True before removal), _app(product, slides); _timeline_slide/_compare_slide
  painters (bodies moved whole; only `lane=` via _alt_lane), bare_lane_names, cross_slide_notes, two deck renderers.
- pdf.py: _timeline_page/_compare_page, LINKS_ANNEX_HEAD, _links_annex, two deck renderers.
- after the painter move (before actions edit): record_2_2+painters+progress_exports+pdf_export+pptx_roundtrip
  "402 passed, 2 deselected in 135.88s" (bytes of the old renderers unchanged).
- actions edited by scratch/Px-builder/edit_actions.py (six actions on the deck, _compare_facts(st, items), _deck_notes,
  _deck_link_parts, R-21 held). _left_off_notes removed (dead).
- record_2_2 after actions edit: "22 passed in 2.12s".
- schedule_words on build BEFORE re-pin: "6 failed, 105 passed" (the six the brief names; same as ATK's P7);
  AFTER re-pin (scratch/Px-builder/edit_words.py): "111 passed in 31.19s". Re-pins: control census exports floor 30 -> 5
  (measured pptx 10 / pdf 7 / xlsx 15: q3_control.py — the left-off "row N"s are gone), census_reads 30 -> 5,
  leaves_tasks_off (exports: no left-off line/lead, K-slides sentence once, = slide parts >= 2; api state kept for Pb),
  LIST_WORDS_LATER -> (), workbook-notes (schedule words "This schedule/comparison needs k slides"), excel control (list words).
- deck_fallback BEFORE: "9 failed, 19 passed" (8 via held, 2 facts via the spy's name AttributeError); AFTER
  (edit_fallback.py: _TASKS_OFF dropped clause, new _ROWS_OFF_MARKED for the mixed pairs, _ROWS_OFF kept for Excel; spy
  re-aimed at render_onepager[_compare]_deck_pptx per call site): "28 passed in 1.30s".
- test_session_payload_uid.py on build: "41 passed" — R-21 (marked decks only) moves NONE of :704/:846/:875 (Excel decks). Unedited.
- R-21 mark (q4_mark.py, record-stripped decks): schedule timeline settings.derived {'list': 'schedule'}; schedule pair
  {'current','prior'}; excel timeline None; excel pair None. => the Title's settings record is the surviving mark.
- schedule_page :1673 re-pinned (K slides, each subtitle "<2.4.0 counts> · slide n of K", no "left off"): the test "1 passed".
  crowd.py (critic's probe) on the build: DECK K 7, subtitles "... 400 activities · slide k of 7".
- web surface_uid BEFORE "2 failed, 27 passed" -> AFTER "29 passed" (workbook Notes: no left-off, K-slides sentence once,
  K from the exported pptx's slide parts; new helper _slides; imports io, zipfile).
- web change_log_complete BEFORE "1 failed, 11 passed" -> AFTER "12 passed" (SUMMARY_COUNTS_ALL absent from Notes: Pa has
  no deck variant (grep: only onepager_compare.py:2183, the old left-off text); K-slides sentence once).
- web window_page "11 passed", page "10 passed": unedited.
## NEXT: new tests/reports/test_onepager_deck_exports.py; HEAD copy at scratch/Px-builder/head for red-first; mutants.
- NEW tests/reports/test_onepager_deck_exports.py on the build: "18 passed in 30.17s" (log scratch/Px-builder/new_tests_build.log):
  F3: K=1 cases incl. record_2_2 T/C, 29-ish population, s30-0, s30-6, LTF 'Plng Pkg' and 'Honeycutt' (all K=1, bytes equal).
  capacity-130 K 3 (pages 45/45/40); s120-3-6 K 4 [40,39,1,40]; compare-300 K 7; cap pair K 3; shaded deck K 3 task on slide 3;
  restored swimlanes ['Flight'] / twin ['Flight (continued)']; alt-text restore deck_json equal: True; LibreOffice pages 3 K 3.
- NEXT: red-first on HEAD copy (scratch/Px-builder/head) with this test file + the re-pinned files copied in.
## RED / GREEN (02:47Z)
- HEAD copy scratch/Px-builder/head (git archive 52435142; import printed .../head/src/...). New file there: "11 failed, 7 passed"
  — red by name: k_slide_parts_in_order, described_once, written_bare, restores_from_its_alt_text, marking_and_the_source_pptx,
  _pdf, the_pdf_carries_one_record, only_cross_slide_links, workbook_of_a_k_slide_deck, key_is_on_the_slides_that_shade,
  libreoffice_opens_k_slides. Green on HEAD (true there too; twins by mutant): F3 x3, restores_the_same_deck x2, law_1 x2.
- Re-pins on HEAD: schedule_words "4 failed, 107 passed" (leaves_tasks_off, calls_it_a_list, workbook-notes, excel_keeps);
  the two control-census re-pins are green on HEAD (>=5 true there) -> twin M8 (inside() -> []) reds both by name;
  surface_uid "2 failed, 27 passed"; change_log_complete "1 failed, 11 passed"; schedule_page crowded "1 failed";
  deck_fallback: collection ERROR on HEAD (imports the deck renderers) -> R-21 red by M7 (clause back): 7 failed by name.
- F3's oracle: the one-slide renderers SHARE _package_deck, so M0 (<Slides>K+1) at first did NOT red F3 ("3 passed") — FELL.
  Fixed: F3 also pins sha256 digests of HEAD's OWN exports (q6_head_f3.py run on the HEAD copy: 35 K=1 cases;
  pptx d703f5a0…, pdf a529da54…, xlsx 95d4c459…); build prints the same three. M0 now red: F3[pptx] by name.
- Mutants (scratch/Px-builder/mutate.py on scratch/Px-builder/mut, a cp -a of the worktree): M0 F3[pptx]; M1 (settings on
  every slide) ONLY described_once ("1 failed, 17 passed" whole file); M2 (record per page) the_pdf_carries_one_record;
  M3 (marking slide 1 only) marking_and_the_source_pptx; M4 (lane as drawn) written_bare (base); M5 (strip CONTINUED)
  written_bare (twin 'Flight (continued)'); M6 (workbook links page 1 only) workbook_of_a_k_slide_deck; M7 R-21 reverted ->
  7 deck_fallback schedule pins; M8 census twin; M9 (compare deck pptx without payload) restores_the_same_deck[pptx]
  (after adding "not rebuilt from shapes" to that test — without it M9 survived: "3 passed").
## RELEASED READERS + 3.10 (02:50Z)
- q7_make.py (build) wrote scratch/Px-builder/decks: list_k3.pptx/.pdf (K 3, links (0,128),(0,1)), pair_k3.pptx/.pdf (K 3),
  *_noxml.pptx (record stripped), sched_k4.pptx (s120-3-6, K 4). q7_read.py under 3.10 -I with 92d64277.pyz (VERSION 2.2.2 in
  web/lodestar_shell.py) and bb33bd23.pyz (2.4.0): BOTH: list_k3.pptx payload True items 130 restored [130] lanes ['Flight'];
  list_k3_noxml.pptx payload False items 130 restored [130] lanes ['Flight'] ("Rebuilt from the deck's shapes");
  list_k3.pdf restored [130]; pair_k3.pptx restored [130, 130]; pair_k3_noxml restored [130, 130]; pair_k3.pdf [130, 130];
  sched_k4.pptx "Nothing restored ...: the record is format 4; this program reads formats 1 and 2." (by design, P5).
- 3.10 -I std-lib probe (q8_py310.py) on a pyz built from the worktree into scratch (released/px-build.pyz, 59 members; the
  tree's lodestar/LODESTAR.pyz NOT rebuilt): K 3/3; onepager_pptx slides 3 <Slides>3</Slides>; onepager_pdf /Count 3;
  compare_pptx 3 / <Slides>3</Slides>; compare_pdf /Count 3; workbook notes "This list needs 3 slides …", "This comparison needs 3 slides …".
- gate (02:49Z): ruff check . "All checks passed!"; ruff format --check . "1938 files already formatted"; mypy "no issues in 195";
  bandit exit 0.
- IN PROGRESS: regression set tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach"
  (LODESTAR_PYTHON310 set) -> scratch/Px-builder/regress.log. Then: twelve POLARIS² files, tests/guards, tests/installer,
  five POLARIS² browser files one at a time.
## REGRESSION (03:25Z)
- tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach" (LODESTAR_PYTHON310 set), worktree:
  "10 failed, 4808 passed, 1 skipped, 2 deselected in 2180.33s". Reds: test_lodestar_pyz.py ×2 lockstep (REBUILD NEEDED: members
  pdf.py, pptx.py, onepager_actions.py) and tests/reports/test_onepager_painters_render.py ×8 (NOT MINE: D2e's G5 file):
  poppler/libreoffice "keeps_the_page[*-dense]" ×4 (assert 57 == 330 … the export's page 1 is the deck's, the model the OLD
  layout) and "rows_left_off_on_the_page_after_the_slide" / "in_the_decks_notes" ×4 (LibreOffice 2 / 3 pages, no left-off text).
  Same file on HEAD copy: "46 passed in 21.05s". => OWNS-CHANGE REQUESTED (export halves of left-off pins; brief missed the file).
- twelve POLARIS² files "313 passed in 47.89s"; tests/guards+tests/installer "1 failed, 564 passed, 5 skipped" (embedded wheel
  STALE: pdf.py, pptx.py, onepager_actions.py — REBUILD NEEDED); browser 4 / caption 2 failed [3],[40] env-only, 1 passed /
  compare 9 / links 45 / page_space 42 passed.
- final (03:34Z, after the _from_shapes docstring): ruff / format / mypy (195) / bandit 0 clean; record_2_2 + deck_exports +
  deck_fallback "68 passed". DONE — RETURN written.
