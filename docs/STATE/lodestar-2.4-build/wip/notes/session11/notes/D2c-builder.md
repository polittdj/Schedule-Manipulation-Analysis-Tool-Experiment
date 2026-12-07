# D2c-builder notes (A177 G2) — started 2026-12-06 09:22Z
- worktree $B/wt/D2c rev-parse HEAD = e3c2e81acdb3383ee8969e3be67e1aa71640152a (OK), clean.
- read: _COMMON-R2 (whole), LEAD-RULINGS-A176 (whole), LEAD-RULINGS-A177 (whole), brief D2c (whole), COMMON-S8, STAGE-RULES, PLAN-R (whole), CONTRACT 22-28 + D6.
- scratch: $B/scratch/D2c/

## QC-3 (on the unchanged worktree e3c2e81, 09:25-09:35Z) — probes re-run from $B/scratch/D2c-brief/probes, outputs $B/scratch/D2c/out/*.out
- import proven: PYTHONPATH=$W/src:$W/tests python -c 'import schedule_forensics' -> .../wt/D2c/src/schedule_forensics/__init__.py
- anchors by name (grep -cF): LANE_PALETTE=( 1, _INK,_MUTED.. 1, contrast_ink 1, inside_ink 1, class _Slide 1, _label( 3, _done_badge 3,
  _item_descr 4, render_onepager_pptx 1, render_onepager_compare_pptx 1, `run, run_color =` 2, _DONE= 1, `Activity: {p.name}` 2 (each module);
  LANE_TONE 0, pptx _ROUND_F 0, def clipped 0 (new). pdf: class _Page 1, _ROUND_F= 1, _legend_glyph 3, encode_runs 4, _SYMBOL_CODES 1.
- A1 tones (tone.out): `equal daylight css True`, `min ink:tone 8.37`, LANE_TONE 1E3C64 D99464 26512C 502967 D1B060 6DB3B3 682133 37461F 30486B 5B472E. STANDS.
- A2 HEAD paints nothing new (head_paint.out): TL `Done: ['Done: Activity 3']`, custGeom 0, W n 0; legend chip fill 8C6D46; SLK `'DS ' in deck False`. STANDS.
- A3 TL fixture (tl_fixture.out): 1 part .428571 px 219.3548 mark; 2 .75 px 407.2258 mark ink 000000; 3 1.0 check; 5 1.0 no mark no check; 4/6 none; 6 check. STANDS.
- A4 SSI (ssi_paint.out): TL/CMP shaded 5 marks 4 whole 1; SWITCHED runs 9 neg 1 inside 0. STANDS.
- A5 INS (inside_slack.out): ('1', inside True, 'DS 1.00 d (was 0.00 d, +1.00 d)'). STANDS.
- A6 extras (extras_paint.out): P1 (unselected) not in deck/pdf; encode minus [('F2', b'DS '), ('F3', b'-'), ('F2', b'2.00 d')]; Tz<100 lines 0. STANDS.
- A7 span geometry prototype (span_points.out): cases 48 bad 0, rect mutant red at corners. STANDS.
- A8 `_Slide().freeform([])` -> ValueError min() iterable argument is empty (executed). STANDS -> guard `if pts:`.
- A9 z-order at HEAD (read): bar, check(_done_badge), _label, _dates — in all four renderers. Span+mark go right after the bar shape. STANDS.
- A10 the layout's Compare run width = text_w(" " + " ".join(delta, slack)) (onepager_compare.py ~1936): painting " "+delta then " "+slack is the same text. STANDS.
- A11 no test names `Done part`/`Done mark`/`_legend_glyph`/`pdf._ROUND_F`/`LANE_TONE`; `name="Done: ([^"]*)"` regexes (test_onepager_compare_page.py:478/512, interop :287) do not match `Done part: ` (R-2). STANDS.
- A12 pptx.py, pdf.py are archive members (build_lodestar MODULES) -> REBUILD NEEDED after build.
- FELL: nothing so far. Decision (GA-D2c-13): pdf.py imports pptx._ROUND_F and drops its own literal (one constant).

## RED (09:31Z) — new tests/reports/test_onepager_progress_exports.py on the UNCHANGED src (only the test file added)
- `PYTHONPATH=$W/src:$W/tests python -u -m pytest tests/reports/test_onepager_progress_exports.py -q -p no:cacheprovider --tb=line -rA`
  -> `90 failed, 12 passed in 7.75s` (out: $B/scratch/D2c/out/red1.out). Reds: AttributeError done_span_points (49) / LANE_TONE (2) / _ROUND_F (1);
  `assert [] == ['Done part: …']` spans; `[] == ['Done mark: …']` marks; legend `assert 1 == 2` (one 8C6D46 chip); slack `('1', [('Activity 1 …')])` no run;
  LAW-1 `'Done part: Area & "Team" <b>'s' in [...]` false.
- The 12 green at HEAD are PINS as the brief says: span[INS] x2 (0 == 0, LAW 2), mark[SLK|INS] x4 (0 marks), no-run TL/CMP x2, alt-text x4 (teeth: M6).

## BUILT (by 09:33Z) — src/schedule_forensics/reports/pptx.py, pdf.py
- pptx: LANE_TONE (10), _ROUND_F = 0.16667, _ARC_STEPS 8, _clip_x (S-H), done_span_points(x0,x1,y0,h,px,left=None) (closed ring, [] when nothing),
  _finished_part (span `Done part: X` freeform in LANE_TONE, mark `Done mark: X` iff px < x1 in inside_ink; `if pts:` guards),
  _slack_ink, _progress_legend, _SLACK_GLYPH/_SLACK_GLYPH_NAME; _label(runs: Sequence[(text,colour)]); both legend loops gain `progress`/`slack` branches.
- pdf: imports LANE_TONE, _ROUND_F (own literal dropped); _Page.clipped(clip, x,y,w,h, fill, *, prst, line, line_pt, name) (`q re W n … Q`, nothing for zero width);
  _finished_part (span re-stroked _WHITE 0.5; mark no line); _label(runs); _legend_glyph(..., *, pt) with progress / slack branches; both loops pass pt=lp.
## GREEN: same command -> `102 passed in 8.43s` ($B/scratch/D2c/out/green1.out). Counts (-rP): TL spans 4 marks 2; CMP 4/3; SSI-T 5/4; SSI-C 5/4 (runs 9);
  SLK 1/0 (runs 4); NEG runs 4; INS 0/0 (runs 2). min ink:tone 8.37, min mark:hue 4.78.
## NEXT: mutants M1-M7 in scratch copies; then MUST-HOLD files one at a time; gate; 3.10 probe.

## MUTANTS (by 09:34Z) — $B/scratch/D2c/mut/run.py, each a cp of src+tests, outputs $B/scratch/D2c/mut/M*.out, summary $B/scratch/D2c/out/mutants.out
- M1 span x0..x1 -> 10 failed: span[pptx|pdf][TL|CMP|SSI-T|SSI-C] + left-end[pptx|pdf]
- M2 run in _DUP -> 8 failed: slack_run[pptx|pdf][SLK|NEG|INS|SSI-C]
- M3 mark at <= -> 10 failed: mark[pptx|pdf][TL|CMP|SLK|SSI-T|SSI-C]
- M4 LANE_TONE[0] = 35 % toward _INK -> 7 failed: test_lane_tone_is_the_rule… + legend[pptx|pdf][TL|CMP|SLK]
- M5 plain rectangle -> 44 failed: test_done_span_points_stay_inside_the_bar[...] (corners)
- M6 slack into the current item's descr -> 2 failed: alt_text[SLK], [SSI-C]
- M7 span x0..x1 for a checked item with no progress_x -> 4 failed: span[pptx|pdf][TL|CMP] (uid 6, the complete summary)

## MUST-HOLD (one file at a time)
- test_record_2_2.py: `22 passed in 2.25s` (TRIPWIRE green)
- test_onepager_schedule_shapes.py `8 passed`; test_pptx_roundtrip.py `73 passed`; test_onepager_legend_caption.py `31 passed`; test_deck_fallback_schedule.py `28 passed`
- test_onepager_progress_layout.py -k 'stage_c_head or committed_24h' `10 passed, 89 deselected` (Z1/Z2/Z3 unmoved); whole file `99 passed in 8.05s`
- test_onepager_painters.py `100 passed in 118.46s` (unedited — _MAIN_BYTES, switch tests hold)
- test_pdf_export.py `2 failed, 40 passed` — the two pdfdetach (environment-only)
- batch1 running (deck, onepager, links, metrics, payload_uid, xml corpus, schedule_words, compare_page, bar_ink)
- batch1 ($B/scratch/D2c/out/batch1.out): onepager_deck `42 passed, 6 skipped`; onepager 45; links 66; metrics 13; session_payload_uid 41; xml corpus 8;
  lodestar_schedule_words 110; web compare_page 18; bar_ink 91 — all passed.
- batch2 ($B/scratch/D2c/out/batch2.out): interop 21; data_date 7; compare_uid 44; fill_and_fit 36; label_drop 25; layout_detect 80; links_resume 29;
  review_2_2 137; review_findings 27; schedule_tables 15; summary_fit 5; uid 41; session_payload 18; _schedule 94; _done_part 62; lodestar change_log 6,
  restore_api 15, schedule 28, surface_uid 26, unique_id 5; web surface_uid 29, change_log 12; monolith_split 88 — all passed.
- test_lodestar_pyz.py `2 failed, 34 passed`: test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim — EXPECTED (archive members pptx.py/pdf.py changed): REBUILD NEEDED.
## GATE: ruff check . `All checks passed!`; ruff format --check . `1851 files already formatted`; mypy src/ `no issues found in 195 source files`; bandit exit 0. No .js touched.
## 3.10 probe ($B/scratch/D2c/py310.py, python3.10 3.10.20, PYTHONPATH=wt/src): pptx Done part 1 / Done mark 1 / custGeom 3; pdf % Done part 1 / mark 1 / W n 3; run via _label both: True.
## Byte sizes TL (sizes.py): HEAD pptx 8693 pdf 3511 -> D2c pptx 9421 pdf 3687.
## UNVERIFIED: LibreOffice drawing of a custGeom span (interop file green but carries no progress deck: grep Stop/progress = 0); PPTX span has no outline over the bar's white edge, PDF re-strokes it; the 1-pt mark under an inside label (by eye: D2e/Pe, R-3). No renders (no budget).
## DONE — RETURN written.
