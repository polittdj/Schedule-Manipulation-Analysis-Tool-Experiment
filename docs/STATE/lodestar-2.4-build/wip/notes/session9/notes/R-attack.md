# R-attack — QC-3 attack on PLAN-R + G1 briefs (D2a, P0, D2t), session 9 / A175's workflow
Tree: $B/scratch/R-attack/t = `git -C $M archive HEAD src tests tools pyproject.toml lodestar` at HEAD 1425f526
(import proven: `.../scratch/R-attack/t/src/schedule_forensics/__init__.py`). Prototype copy (scratch only, NOT a build):
$B/scratch/R-attack/proto = t + (a) extras folded into labels, (b) OnePagerItem.done_part + `_done_part` + VALUES_WIDTH 12 /
"Done part" / 12th cell only when set, (c) Timeline `progress` legend entry by the briefed shade_shows. Probes: $B/scratch/R-attack/probes/.
Nothing in M edited; no git write. Status: DONE.

## Held (executed, each command run from $T=…/R-attack/t with PYTHONPATH=$PWD/src:$PWD/tests)
- Anchors: every name in D2a "IN", P0 "IN", D2t "IN" found on HEAD (grep by name; PHASE/LANE/FLAG via the tuple at tables:127).
- wit.py → `… 4593 1.0 … 0.002597`, `… 6997 51.0 … 0.737582`; Leveled `6997 49.0 … 0.712773`. frac4136.py → `round6 0.275048` /
  `0.276462`, `non-summary with Stop 108`, `summaries in progress 162`. judge_d.py on the 3 real MSPDI → IDENTICAL to R-judgeD's out.
- census.py: the 108 Stop tasks ARE items of `_ssi()` (`stop tasks 108 of them items 108`), 4593/6997/4136 items; `complete summaries
  117 items 117`; `in-progress summaries 162 items 161`; `in-progress non-summary NO Stop 0`; left_out only `{'project': 1}`.
- shade.py (plan's arithmetic on HEAD layouts, item alone): 4593 `px 141.2991` vs x0 139.58 (sliver), 6997 `652.5157`, 4136 `338.4565`.
- sched_zero: Z1/Z2/Z3 layouts and six export digests = the brief's; unmoved on the prototype too.
- pytest HEAD: record_2_2 `22 passed`; bar_ink `12 passed`; window `15 passed`; session_payload_schedule `94 passed`; date_runs
  `92 passed, 1 skipped`; schedule_model `6 passed`; deck_fallback_schedule `25 passed`.
- PROTOTYPE (pins that must move): over 20 files (schedule_tables, deck_fallback, session_payload{,_uid,_schedule}, schedule_model,
  schedule_shapes, window, record_2_2, schedule_task0, lodestar schedule/_card/_actions/_words/_page(539)/_surface_uid/_restore_api/
  _studio_schedule_controls, pptx_libreoffice_interop) ONLY `test_session_payload_schedule.py::test_a_row_is_padded_to_its_width_and_a_
  longer_one_refused` and `test_onepager_schedule_model.py::test_an_excel_lists_document_and_items_are_what_they_were` went red — both named.
- roundtrip.py (prototype): SSI compare through pptx/pdf/xlsx: `items 2125 with done part 108 equal True` (both sides; PRIOR's travel: LAW 1 D-3).
- VALUES_HEADERS is only written by payload_tables (Excel record sheet) and the reader skips row 1 (`if n != 1`): no pptx/pdf digest
  moves, old readers ignore the header. pptx `_app` already writes `<Slides>1</Slides>`.
- census648.py (old seam, 648, 47 s): `F2 … 526`; left_off 3+34 = 37; below 5.0 without left_off 78+7 = 85; FIVE all `label_pt 4.6
  left_off False legend_note False`: timeline-228-long-lanes+dense+long-tasks+risks, compare-030-long-lanes+dense+risks,
  compare-066-long-lanes+dense+long-tasks, compare-084-long-lanes+dense+renames+reordered, compare-282-long-lanes+dense+full-span+renames.
- 2.3 branch origin/claude/lodestar-app-updates-q4xos3 (580e652e): deck_oracle.py has DeckFault/DeckExpect/_order/_slides/_rows/_lanes;
  `appended 49` (29 timeline / 20 compare).
- D2t: tone.py reproduces every tone, the four ties, `jarvis inside:tone 6.57`, `contrast sep 1.067`, `daylight mark 4.78`. Only the
  two sheets define --viz-N/--lane-K; no test byte-pins either sheet; sf-themes.css is not an archive member, lodestar_tokens.css is.
- G1 OWNS sets disjoint; G2-G6 tables disjoint within each group (by hand).

## Findings
- RA-01 GAP — committed fixtures carry the witnesses the brief builds by hand or not at all. `tests/fixtures/golden/ssi_hardfile_24h_uid155/
  Hard_File_updated4_24h.mspdi.xml.gz` → `267 99.0 … Stop 2026-10-27 13:00:00 0.0` (Stop == Start: nothing drawn at 99 % — NO test
  in D2a), `302 … 1.0`, `385 … 1.0`, `389 67.0 … 0.75`; `golden/fuse_ltf/Large_Test_File2.mspdi.xml.gz` → `6997 52.0 … 0.091498`
  (A174's "52 %, 9 % shaded"). Remedy: D2a adds an in-suite witness test over these (UID 267 → done_part None, no progress_x, no
  `progress` entry from it; 302/385 → == p.x1, no mark/check; 6997@52 → 0.091498).
- RA-02 GAP — D2t daylight: lighter.py → `polaris:daylight darker tone on hues [1, 3, 4, 7, 8, 9, 10]` (3 lighter) — ruling 22 says
  "lighter shade"; one slide mixes darker and lighter done parts; forcing lighter leaves the white ink at `2.52` (< 4.5). Not an
  L-decision nor an operator question. Remedy: add L-14 (or ask), options: darker as built / lighter + per-region black ink / no text
  over the done part.
- RA-03 GAP (L-1 numbers) — `complete summaries 117 items 117` in each SSI file get a whole-bar shade; JUDGE-D row 4: MS Project's
  Gantt Chart draws no summary progress. L-1 should carry this count beside ruling 24.
- RA-04 NOTE — D2a item 7's slack_legend drops plan9 b.5's "target_name non-empty" clause; SlackInfo.target_name is "" for an undrawn
  target (onepager.py:547 docstring) → "DS: driving slack to  (working days)". Remedy: `target_name if target_name and fits else Unique ID`.
- RA-05 NOTE — the done-part parser is unnamed; with the percent's `_NUMBER` (`.5` → False, `nan` → False) ".5" is refused as "not a
  number between 0 and 1", not the brief's "no export writes". Remedy: name the parser (float() with try, or move ".5").
- RA-06 NOTE — "162 in-progress summaries" are 161 items (UID 0 left out as the project); a test asserting 162 items fails.
- RA-07 NOTE — floored corner on the SSI pair: corner.py (HEAD layouts, 5 windows) 0 disagreements; corner_geo.py `{'bars': 29376}`
  with 0 floored-and-cut, 0 DISAGREE, 0 zero-width. The corner is hand-only (a 2-day bar starting the day before a ≥ ~1-year window).
- RA-08 NOTE — in a `git archive` copy (no 00_REFERENCE_INTAKE) tests/lodestar/test_lodestar_server.py reads `34 failed, 162 passed`
  on HEAD too (`FileNotFoundError … 00_REFERENCE_INTAKE/mpp/Jacked Up Schedule 1.mpp`): environment-only for archive copies.
- RA-09 NOTE — SAID_MIXED_THE_OTHER_WAY (PRIOR schedule, CURRENT Excel): the new words claim lost "finished parts (where its shading
  ends)" though Compare never shades PRIOR. Wording only.
## UNVERIFIED
MS Project's rounding of the progress bar; "fits at 5.00 pt" for the FIVE (needs the ladder); Compare legend/slack prototypes (not built);
browser files; F-1's 14-pt label.
