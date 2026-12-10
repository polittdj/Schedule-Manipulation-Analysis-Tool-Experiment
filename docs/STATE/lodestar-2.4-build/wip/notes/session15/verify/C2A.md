# C2A — `_done_part` consults the segments (C', R-86) — notes AS I GO
T = build/wt/SPL (detached e0a0c215 + S0/S1 uncommitted). No predecessor C2A notes. Scratch: build/scratch/C2A/.
Import proven: schedule_forensics.__file__ = T/src/schedule_forensics/__init__.py.
Read whole: _COMMON-S15-BUILD.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (R-74..R-88), DESIGN-v2 §3 + §4 (Common first two, C'),
ATTACK-PA1, ATTACK-PA2, S0-RETURN, S1-RETURN, S1.md, lodestar_schedule.py whole, S1's diff of schedule_read.py.

## MAP for (3) — where a slide's explanatory text is built and who paints it (read in the tree, by name)
- PPTX: reports/pptx.py `timeline_read_me(risks)` / `compare_read_me(status_label, risks)` build the foot read-me;
  pptx `_footer(...)` paints it (Timeline call `_footer(s, lay, source, timeline_read_me(risks_drawn), lay.x1)`, Compare
  `_footer(s, lay, source, compare_read_me(lay.status_label, risks_drawn), lay.summary_x1)`).
- PDF: reports/pdf.py imports both builders; its own `_footer(pg, lay, source, right, readme)`; two call sites (Timeline,
  Compare).
- Studio slide (web/static/lodestar_slide.js `paint`/`legend`): paints NO read-me line at all (grep: no "read-me", no
  "data date" foot); it paints the layout's header (Title, Subtitle) and `L.legend`.
- Printed sheet (web/static/lodestar_studio.js `printPages`): the same SVG painter per page + `printedSource()` (the source
  line only). No read-me.
- What EVERY painter reads: the LAYOUT — `Layout.subtitle(+lines)` and `Layout.legend`. Built in TWO modules:
  reports/onepager.py (Timeline layout; legend head list, `left_off_subtitle`) and reports/onepager_compare.py (Compare
  layout; its own legend list and its own `left_off_subtitle` call).
- A new legend KIND: every painter's legend has an `else` branch that draws a SWIMLANE SWATCH for an unknown kind
  (pptx.py Timeline + Compare legend loops, pdf.py `_legend_glyph`, lodestar_slide.js `legend`) -> a new shape that lies.
- The per-slide count needs to know WHICH drawn items were treated; OnePagerItem carries no such fact (done_part None is
  also "in progress, no Stop"); only `doc.schedule` (live) knows -> lost on restore.

## QC-3 — assumptions (attacked; verdicts filled as run)
- Q1 `_done_part`'s only caller is `document()` (grep: lodestar_schedule.py one call); restore never calls it (reads the 12th cell).
- Q2 Compare's current shade is the current doc's `done_part` (onepager_compare `current_done_part=it.done_part`, `current_part`).
- Q3 the reader's segments on the twin = S0's table (S0/S1 tests; re-run before/after).
- Q4 red premise: on S1's tree 6997's done part = 0.736842.
- Q5 doc.notes reaches: studio notice "Read with an assumption" (`_e`-escaped items), the xlsx "Notes" table, Compare's
  "How each schedule was read" (`sheet_notes`: `f"{doc.source}: {n}"`), the fields-chosen toast; NOT the record: restore's
  notes = `schedule_sentences(mapping, left_out, drawn)` only. G35 pin `test_a_documents_problems_and_notes_are_one_function_
  of_what_the_record_carries` states notes = f(record): names added in `document()` make that FALSE for a doc with a treated task.
- Q6 done_part None -> `_values_row` writes 11 cells (read; test).
- Q7 ONE seam for the slide sentence: FELL (map above). Q8 the restore keeps the sentence: to be shown (restore_probe.py).
## PLAN (written before the first edit)
- `_done_part` = None if `_unshaded(task)` else `_shaded(task)` (old body renamed `_shaded`, byte-identical body).
- `_unshaded(task)`: "" unless `_shaded` non-None; withheld -> reason; >=2 segs and any seg END date < done date (Stop, or
  Finish when complete) -> STOPPED.
- document(): per drawn task with a reason, one note `“name” (Unique ID n) is drawn unshaded: why.` appended after
  schedule_sentences' notes. (3) NOT built: STOP with the map. (4) probe.

# ===== C2A (second agent, after R-90) — continues; the predecessor's STOP was ruled on by R-90 =====
Read whole (this agent): _COMMON-S15-BUILD.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (R-74..R-90), DESIGN-v2 §3 + §4 Common
+ C', ATTACK-PA1, ATTACK-PA2, S0-RETURN, S1-RETURN, predecessor's notes/draft. T still UNEDITED at start (git status = S0+S1 only).
Predecessor's draft (scratch/C2A/draft) follows R-86's Stop-date rule: NOT used as is (R-90: the DRAWN done point).
BEFORE run: part 1 by predecessor (scratch/C2A/before/SUMMARY.part1.txt, on T = S1 state), part 2 by me on
scratch/C2A/before_tree (diff -rq src/tests == T: identical) -> scratch/C2A/before2/SUMMARY.txt.
## QC-3 (R-90's plan) — assumptions, each attacked on the unchanged tree
- A1 `_done_part`'s only caller is document(); restore reads the 12th cell (grep).
- A2 Compare shades ONLY the CURRENT bar from the current doc's done_part (onepager_compare: from_current/current_done_part;
  PlacedCompare docstring "a ghost is never shaded"); so on Compare the notice is about the CURRENT document only.
- A3 the drawn done point = start.date + k days (onepager.progress_x: a + part*(b-a), x linear in date, part = k/days;
  shade_shows docstring "a schedule's done point is day k of its bar"); complete / k>=days / same-day: the finish date.
- A4 red premise: on S1's tree 6997 (twin) done part 0.736842.
- A5 PlacedCompare.key / Placed.key = the drawn doc item's key; risks kind == "risk".
- A6 page notices never reach an export: PageModel.notices used only by _notices (page HTML) and studio_state JSON; print CSS
  hides all but .ls-print-zone.
- A7 synthetic schedules in lodestar/web tests carry no TimephasedData (grep: only splits/read/engine/importer tests do) ->
  their documents cannot move.
## IN PROGRESS (as of the first edit)
- EDITED T: web/lodestar_schedule.py (STOPPED, unshaded_why, unshaded_named, _done_part -> _shading(part, done point));
  web/lodestar_studio.py (import of LEFT_OUT_CAP, STOPPED, unshaded_named; `_unshaded_notices`; ONE call in page_model).
  NEW tests/lodestar/test_lodestar_stopped_tasks.py (not yet run).
- probes written: scratch/C2A/probes/population2.py (head vs tree, every committed schedule), export_probe.py (member
  hashes, no-treated decks, run per tree), f3_cases.py (F3 per-case hashes, per tree).
- NEXT: when before2 finishes -> run new tests on before_tree copy? (RED: needs ls.STOPPED -> run the red pass on a copy of
  T with lodestar_schedule.py/lodestar_studio.py reverted to HEAD), then GREEN on T; population2; f3_cases both trees; re-pin.
## DONE so far (C2A second agent)
- BEFORE (S1 tree = scratch/C2A/before_tree, identical src/tests to T at start): 56 files run one by one; all green but
  test_lodestar_pyz.py 2 failed (S1's expected lockstep). Logs: scratch/C2A/before/SUMMARY.part1.txt + before2/SUMMARY.txt.
- RED (copy scratch/C2A/red0 = T with lodestar_schedule.py = HEAD + stub names STOPPED/unshaded_why->""/unshaded_named->()):
  `pytest tests/lodestar/test_lodestar_stopped_tasks.py` -> "12 failed, 4 passed in 4.07s" (red0.log); 6997:
  "assert (0.736842 is None)". The 4 green there are invariants (reader premise, no-blocks plan keeps every part,
  Compare[prior] says nothing, carried fields equal) — their teeth come from mutants.
- GREEN on T: "16 passed in 3.63s" (after fixing a test bug: the May shift applied to UID 13 of every plan -> withheld).
- POPULATION (probes/population2.py, HEAD module vs tree, mapping lane std:Name include std:Active, 68 files = 43 tracked
  MSPDI + 25 intake .mpp through the bridge): "FILES 68 DRAWN 23562 CHANGED 220 — every change named by the rule";
  every changed item differs ONLY in done_part (HEAD non-None -> None), = R-90's rule computed in the probe, = MPXJ_W's
  table on the 25 .mpp and the two conversions; document fields otherwise equal (notes included); every task (drawn or not)
  differs only where the rule names a task HEAD shades. Per file: Large-Test-File family (8 files) the same 23 UIDs
  [629, 1489, 3849, 3858, 3948, 4136, 4198, 4616, 4617, 4642, 5236, 5376, 5452, 5505, 5540, 5541, 5543, 6565, 6890, 6997,
  7113, 7206, 7260]; Hard_File_updated2/3 [210]; Hard_File_updated3_24hr / updated4 24h [210, 403]; 24Hour Calendar [4, 21];
  every other file [].
- HAND ARITHMETIC (date + bc, not Python) against S0's table (twin, Large_Test_File.mpp entry): k = floor(days*num/den+1/2)
  6997: 133 d, 2361/3201 h -> k 98, D 2025-02-07; non-last end 2024-11-01 < D -> UNSHADED (was 98/133 = 0.736842)
  5541: 224 d, 4137/5385 h -> k 172, D 2025-01-10; ends 11-01, 01-10: 11-01 < D -> UNSHADED (01-10 = D alone would keep)
  5540: same k 172, D 01-10; ends 09-17, 01-10 -> UNSHADED
  5543: 224 d, 4809/5385 h -> k 200, D 2025-02-07; end 2025-01-10 < D -> UNSHADED
  3948: 372 d, 7665/8937 h -> k 319, D 2025-01-03; ends 11-01, 11-27, 01-03 -> UNSHADED (was 319/372 = 0.857527)
  6565: 196 d, 2745/4713 h -> k 114, D 2025-02-07; end 01-24 < D -> UNSHADED
  6890: 280 d, 5313/6729 h -> k 221, D 2025-02-07; ends 11-27, 01-03 -> UNSHADED
  3951: 473 d, 9513/11361 h -> k 396, D 2025-01-03; end 2025-01-03 = D (NOT strictly before) -> KEPT 396/473 (not in list:
        a real-file instance of "a stop that begins at the done point")
  7262, 7265: 0 % -> no done part, segments present -> not treated (not in list). All eight agree with the probe's list.
- F3 SPLIT re-pin (tests/reports/test_onepager_deck_exports.py, F3 block only): per-case hashes (probes/f3_cases.py) head vs
  tree: ONLY large-test-file-Honeycutt moves (pptx 2c76c3a5 -> d47557e9, pdf d1ef08c4 -> e6efe57d, xlsx cbf700d6 ->
  3eb3629c); Plng Pkg and every other case identical. F3_DIGESTS UNCHANGED (old digest reproduced with 3948's part put back
  = 319/372 = 0.857527 by hand); new F3_MOVED / F3_MOVED_NOW; the session's unshaded drawn items asserted == ['3948'].
  RED: the OLD test file on the new tree (scratch/C2A/oldpin) "3 failed" (digest 54a6192f != d703f5a0 …); my new test on
  red0 (S1 behaviour) "3 failed" (assert [] == ['3948']). GREEN on T: "3 passed in 11.37s".
- MUTANTS (copies, scratch/C2A/mutants/SUMMARY.txt; run: stopped tests + F3): all 9 red BY NAME —
  M1 at-or-before 9 failed (incl. table tests); M2 no-withheld 6 failed; M3 complete exempt 8 failed; M4 notice keys from all
  doc items 1 failed (window test); M4b unshaded_named ignores keys 1 failed (window test); M5 leak into doc.notes 3 failed
  (Timeline page test, carried-fields test, F3[xlsx]); M6 Stop date instead of drawn point 6 failed; M7 gate removed
  (withheld 0% named) 3 failed; M8 Compare reads PRIOR 2 failed. Population probe has teeth: under M1 it fails on
  fuse_ltf (adds 3951, 3981 — stops beginning AT the done point).
- EXPORTS of decks with NO treated task (probes/export_probe.py through the server, Timeline + Compare, pptx/pdf/xlsx,
  every member hashed, before_tree vs T): quiet.xml and kept_stops.xml IDENTICAL member for member; the control
  treated.xml differs (slide1, customXml record, two workbook sheets) — the probe can see a change.
- 3.10 (-I -S, on a COPY: -I wrote 18 cpython-310 .pyc into T/src on my first try — DELETED, none other existed): stdlib
  only; done parts = WANT; notice "3 bars are drawn without shading…", 5 items.
- GATE so far: ruff check . clean; ruff format --check . clean; mypy src/ Success (195 files); bandit exit 0.
- AFTER run (T, 56 files one by one) started -> scratch/C2A/after/SUMMARY.txt.
## FINDING -> STOP for the lead: pins in TWO files I do NOT own move (each explained by a stopped task)
AFTER run (T): tests/reports/test_onepager_progress_layout.py "7 failed, 92 passed"; test_onepager_progress_exports.py
"10 failed, 157 passed" (both green BEFORE). DESIGN-v2 §4 C' named test_onepager_schedule_model.py + test_lodestar_schedule.py
(both stay GREEN) — the real list is these two. Each failing assert, and its stopped task:
- progress_layout::test_the_committed_file_s_witnesses [prior-6997 0.736842], [prior-4136 0.27477], [current-6997 0.710145],
  [current-4136 0.276181] -> None (6997, 4136 in the 23-UID list of every Large-Test-File file).
- progress_layout::test_the_committed_24h_file_and_large_test_file_2_witnesses [fuse_ltf/Large_Test_File2 6997 0.091163],
  [... 4136 0.164627] -> None (same two UIDs, LTF2's list).
- progress_layout::test_only_non_summary_tasks_with_a_done_day_carry_a_done_part: its own oracle set (percent/Stop only)
  now holds the treated UIDs the document no longer shades (set check + counts (108, 107, 609)).
- progress_exports SSI census (SSI_SPANS = {6673, 3849, 3858, 7195, 7199}, windowed 2025-01-01..06-30): 3849 and 3858 (both
  in the list) lose their span and mark: spans 5 -> 3, marks 4 -> 2 — in test_each_exporter_paints_one_done_span_per_shaded_item
  [pptx/pdf x SSI-T/SSI-C], ..._one_done_mark_per_bar_done_short_of_its_end [same 4], test_the_pdf_span_restrokes_..[SSI-T/C].
NOT edited (not owned). Proposed re-pins for the lead: see RETURN.
## END STATE
- AFTER run complete (scratch/C2A/after/SUMMARY.txt): 56 files; all rc=0 except pyz (2 lockstep, as BEFORE) and the two
  non-owned files above. Census diff probe: want - got == the 23 treated UIDs on both SSI documents (got - want empty).
- red0 rerun with the final test file: "12 failed, 4 passed in 3.69s"; T: "16 passed".
- RETURNED STOP: lead to rule on re-pinning test_onepager_progress_layout.py / test_onepager_progress_exports.py.
- EXACT NEXT STEP (if the lead gives me those files): re-pin by name — witnesses 6997/4136 -> None with the hand reason; the
  census subtracts the MPXJ_W-predicted treated set (independent) and recounts; SSI_SPANS minus {3849, 3858}.
