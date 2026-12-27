# D2-plan notes (started)
- started; no predecessor notes existed.
## done
## in progress
- reading contract, maps
## next
- 12:17Z read COMMON, brief, CONTRACT (ask, rulings 1-18, G7 G8 G9 G10 G34 G38 G39 G40 G41 G42 G43 G49 G50 G51 R-L1 D6 D7 stage table), STAGE-RULES, REST-OF-C-PLAN (a), P2 brief (model), S8-lead LESSON (must-hold list is the planner's guess; only the lead's whole regression set finds the file nobody named), both maps.
- scratch copy: $B/scratch/D2-plan/t = git archive 254ea1f9 (src tests tools pyproject.toml lodestar docs/STATE/lodestar-2.4-build). Main HEAD now a54b6a97 (docs only since 254ea1f9).
- (before 12:24Z) tone probe: $B/scratch/D2-plan/probes/tone.py (+ tone.out). RAN on copy t: option C (tone = hue mixed 35% AWAY from the bar's inside ink) keeps inside ink >= 6.56 on the tone in every view and print; D6-literal (A) min 2.83 (bright/print). Separation hue:tone C 1.07..1.84. -> design default C.
- found: _SLACK_WHERE in web/lodestar_studio.py ends "the slide itself does not draw driving slack yet." (no test pins it; grep). Builder F edits lodestar_studio.py now -> the sub-stage removing it goes after F.
- design so far: extras folded into Placed.label (zero painter change); slack run new field `slack`; progress/progress_x; ADDED_2_5_ITEMS=(progress, progress_x, slack) on both item classes; CompareRow.current_percent.
- NEXT: prototype in $B/scratch/D2-plan/proto; run tripwires.
- (before 12:24Z) prototype built: $D/proto = copy of t + probes/make_proto.py + make_proto2.py (ADDED_2_5_ITEMS, progress_x(), extras_text(), slack_run(), slack_legend(), legend 'progress'/'slack', CompareRow.current_percent, build_layout(extra_fields=)). Import proven (proto/src).
- CORRECTION: the times 12:40Z/12:55Z first written here were estimates (wrong); `date -u` read 12:24:02 when the date_runs run started.
- proto tripwires: test_record_2_2.py "22 passed in 3.23s" (proto); mutant proto_m1 (progress legend unconditional): "3 failed, 19 passed" (timeline-pptx, timeline-pdf + the mutation-twin). test_onepager_window.py on proto: "2 failed, 13 passed" (test_without_a_window_the_slides_are_the_pristine_slides, test_with_the_dates_at_the_bar_the_slides_move_only_where_the_ruling_moves_them); with `_ADDED_ITEM_FIELDS += op.ADDED_2_5_ITEMS` in proto's test: "15 passed in 0.36s".
- 12:24Z date_runs on proto running (the harness backgrounded it at 120 s; waiting, no second process).
- date_runs on proto (unpatched test): "3 failed, 89 passed, 1 skipped in 125.92s" — test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_field, test_the_layout_json_carries_the_new_keys_on_every_item, test_switch_off_is_the_pinned_2_2_population. With ADDED_2_5 stripped/allowed (5 lines patched in proto's copy): those 3 "3 passed in 58.10s".
- probes/sched_same.py: pristine t and proto print IDENTICAL Z1/Z2/Z3 lines (layout less ADDED_2_5, pptx, pdf of a zero-% / no-extras / no-target schedule, Timeline and Compare, target with show off). Mutant proto_m1: Z1 moves (layout bf6f1cb8…, pptx 72976e3a…, pdf bb141b0b…). Outputs: probes/sched_same.{t,proto}.out.
- observed: a schedule slide at 40% shows the 'Complete' legend entry with no item complete (item_done False is not None) — pre-existing.
- re-ran: format_days ['12.00 d','-3.50 d','0.00 d'] signed ['−3.00 d','+0.00 d','+0.00 d'] MINUS 0x2212. Neutral ink muted:ground min 5.0 (polaris:apollo), lodestar 5.62..12.85, export _MUTED on white 5.83.
- probes/oracle_extras.py on proto: E2 "faults 0", E12 (12 tasks, a 122-char value, 295-char label) "faults 0 … own-rows 4" — folding extras into Placed.label passes the UNCHANGED oracle.
- build_layout callers in src: only web/onepager.py:247 and :256 (grep).
- NEXT: write $B/plan9/D2-PLAN.md, then 6 briefs.
- WROTE $B/plan9/D2-PLAN.md (a)-(h). Sub-stages: D2a (G1, after F carried in: F edits onepager.py::size_notes), D2b/D2t/D2c (G2), D2p (G3), D2e (G4).
- NEXT: $B/plan9/briefs/_COMMON-D2.txt then D2a.md D2b.md D2t.md D2c.md D2p.md D2e.md.
- WROTE briefs: $B/plan9/briefs/_COMMON-D2.txt, D2a.md, D2b.md, D2t.md, D2c.md, D2p.md, D2e.md. DONE; returning.
- UNVERIFIED (also in plan (g)): painters' rendering; onepager.js/onepager_compare.js not read; Polaris² schedule docs; long target name in legend; muted ink on lane band w/o halo; tone hex in probe used Python round (banker's) not half-up; whole regression set on proto not run; Compare with risks on proto not run.
