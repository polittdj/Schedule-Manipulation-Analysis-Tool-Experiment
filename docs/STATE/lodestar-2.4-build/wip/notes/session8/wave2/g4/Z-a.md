# Z-a notes (builder of Z items 1,2,3,4,7; no browser)
Started 2026-12-05 10:09Z. Worktree $B/wt/Z detached at 56179b23.
- Import proof: PYTHONPATH=$PWD/src python -c "import schedule_forensics as s; print(s.__file__)" -> /tmp/claude-0/s/422178489013/scratchpad/build/wt/Z/src/schedule_forensics/__init__.py
## In progress
- reading anchors (C-core file plan()/_Reader/Form/Page/Live; plan table (a))
## Anchors found
- C-core file: plan(), _Reader, Form, Page, Live, _text; LANE/PHASE/AREA/PICKER/FLAG/WIDER/NOBODY; sentinels.
- studio: _FIELD_OPTIONS="lane include add remove", _SLACK_OPTIONS="target-set show-on change-on"; _take_fields (lsTakeForm<Sfx>), _target_picker, _slack_section, _switch_form; PICK_CAP 300; LEFT_OUT_CAP 100 (lodestar_schedule); MAX_HELD 4.
- server: _FORM_ROUTES (form door keeps FIRST of a repeated key: parse_qs v[0]); restore upload routes /onepager[-compare]/restore/upload.
- history: capture/CONTENT/MESSAGES; refusal = _warn -> _tell (msg, is_error True), no step.
## Plan (QC-3 assumptions to attack)
A1 the helper can bring every listed state through real routes (probe p_states.py)
A2 a schedule beside an empty slot cannot take a target (SK8L-05) -> refusal
A3 a 10h CURRENT dropped after change ON: does the pair keep change ON? (A1 keeps fields; slack?)
A4 crowded schedule -> density sentence "rows ... 1 swimlanes" (P2V-6)
A5 census per (state, option): oracle = typed per SLOT kind / PAIR kind tables (C-M4 §1 + rule), never read off the page
## Done
- helper tests/lodestar/schedule_page.py written; p_states.py: ALL 31 states build through routes (each <0.5 s). A2 SURVIVES (sched beside empty: target/switches refused, asserted in builder).
- A3: c-two-days-after-change -> slack (4, True, True): "Change from PRIOR: shown" across 480/600 with NO line saying why -> candidate FINDING ZF-01 (verify the change is not computed).
- A4: crowded must be ONE lane, all tasks overlapping (P2's probe: 400 tasks one lane -> "115 rows across 1 swimlanes"); fixture changed to crowd-only file.
- nofields: "add" form still offered (std fields WBS, Duration, Actual Start, % Complete, Summary, Active).
- weight test: bound must come from the LEAD (cannot ask mid-run) -> measure in scratch, report; no invented bound in the file.
- ZF-01 reproducer: scratch/Z-a/zf_change_two_days.py -> "FINDING ZF-01: change ON across two day lengths, no line says it is not computed" (per_day 480 600 | switches {(4, True, True)})
- ZF-02 reproducer: scratch/Z-a/zf_crowded_rows.py -> "... and 115 are drawn, in 115 rows across 1 swimlanes. ..." (P2V-6 confirmed)
- forms of a page (p_forms.py): undo/redo/marking/quit/today/upload x2/mapping.../swap/clear/example/target x3/slack x2/risks upload/title/window/links/restore upload. /quit EXCLUDED from the walk (stops the server). No visible control outside a form in c-target / t-mapped.
## In progress: writing tests/lodestar/test_lodestar_schedule_page.py (census, walk+stale, ways out, reader unit, registry facts)
## test file written; census: 19 red on first run -> my oracle errors fixed (banner reader = #lsBanner; /api answer = its banner; Excel pair line does not name take-fields) + findings:
- ZF-03 (gap): show/change ON with no target ACCEPTED (one step) though the page hides it (c-mapped, c-rebuilt, c-unmapped, c-half-mapped, c-six-extras, c-let-go). scratch/Z-a/zf_switch_on_no_target.py -> "FINDING ZF-03 (c-mapped): a switch turned ON with no target is accepted, not refused by name". In the census as ANSWERED_OTHERWISE (typed x, tree's + let through on those rows only).
- ZF-04 (note): Timeline restored/let-go schedule: no "Driving slack is on the Compare page" line (held schedule has it). scratch/Z-a/zf_timeline_notheld_line.py -> "t-restored: lines naming target-set: []". Typed as pair kind timeline-notheld.
- ZF-05 (gap): empty pages' "Choose a file"/"Choose the PRIOR|CURRENT list" = <button type=button data-ls-pick> outside forms, visible no-js, dead (P1's browser hygiene test covers only example/schedule states). scratch/Z-a/zf_dead_and_says.py -> "ZF-05 t-empty: visible buttons outside every form: [('button', 'list')]"
- ZF-06 (note): empty pair Swap / Clear both: no change, no step, banner "Prior and current swapped." / "Both lists cleared." -> same script, "ZF-06 /onepager-compare/swap: steps +0, banner on next page: 'Prior and current swapped.'"
- harness fixes: stale test consumes F1's sentence (GET) before the stale post; stale bodies use _chosen() (first real option / target 3); ways-out for a waiting slot: control or line per part.
## GREEN on tree: tests/lodestar/test_lodestar_schedule_page.py "467 passed in 27.08s"
## Mutants (scratch/Z-a/mut/<M>/src; log scratch/Z-a/mutants.log)
- M1 pair line "Driving slack needs a .mpp in both slots" removed -> census "15 failed, 326 passed" (c-sched-excel-*/c-mixed-held target-set/show-on/change-on ...)
- M2 Hide only `if can` (hidden with no target) -> census+ways out "8 failed, 364 passed" (c-both-on-cleared-show-off, ways_out[c-both-on-cleared] ...)
- M3 _done records twice -> walk "20 failed, 11 passed"
- M4 clear only when both -> "2 failed, 370 passed" ([c-mixed-held-target-clear], ways_out[c-mixed-held])
- M5 (own) fields form carries hidden extraN -> stale first SURVIVED ("31 passed": my oracle took hidden extraN as the form's own); fixed _own() (a form with visible controls owns only them) -> M5 "22 failed, 9 passed"; tree stale "31 passed"
- R1 (own; helper copy) reader posts disabled controls -> reader unit test FAILED by name
## Weight (scratch/Z-a/p_weight.py; NOT a test: the bound is the lead's)
- SSI pair Text10/Flag18 + Text2 + % Complete, target 152: GET /onepager-compare 137,048 B 0.027 s; /api/state 119,752 B 0.013 s; picker 14 options = 14 items; swap (form) 0.004 s; /api/swap 122,544 B 0.018 s
- include std:Active (left-out past cap: 1,994 / 1,343 left out; 132 / 783 selected): GET page 1,363,637 B in 2.036 s; left-out names on page 200 (= 100 per card, cap holds); swap 0.045 s
## Final (date -u read: 2026-12-05 10:30Z)
- GREEN: test_lodestar_schedule_page.py + tests/guards/test_browser_resolver.py "472 passed in 25.34s"; whole-tree ruff "All checks passed!", format "1716 files already formatted". git status: only the two new files. No archive change.
- NOTE: earlier section times in this file were estimates and have been removed (rule: read date -u).
## Next step (if resumed): hand back (SubagentHandback). Not done by Z-a: session 7's rows 26-55 (Z's return, not Z-a's), the weight TEST (bound owed by the lead).
