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
