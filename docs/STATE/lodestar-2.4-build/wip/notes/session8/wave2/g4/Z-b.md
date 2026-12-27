# Z-b notes (builder of Z items 5, 6, 8; browser file + additions to the no-browser file)
Started 2026-12-05 10:31Z (date -u). Worktree $B/wt/Z detached at 56179b23; holds Z-a's two uncommitted files.
## Done
## In progress
- reading Z-a's helper + file; run Z-a's file once
## Next step
## UNVERIFIED
- 10:40Z Z-a's file run once: "467 passed in 25.43s" (green, as testified).
## QC-3 assumptions (to attack with probes, scratch/Z-b/q*.py)
- A1 C-core `_leaks` finds a DRAWN sentinel in all six exports (witness: an absence check with teeth)
- A2 a value of an unselected field ("Kept" Text4, "North" Text3) is absent from the page, present when selected
- A3 JSON door refuses a repeated key (400 "a request field is repeated"); form door keeps the first
- A4 form door == JSON door session (capture) for the same body (the api needs page=compare)
- A5 picker form posts target=N to /onepager-compare/target
- A7 print hides .ls-sched by visibility; mutant .ls-sched{visibility:visible} shows a left-out name
- A8 a cross-site GET of /api/state -> 403, sentence survives
- A9 no legitimate <b> element on a schedule page (oracle for escaping)
- scope note: item 2's BROWSER half (C0-3 "held to a REAL no-script browser") was not built by Z-a -> I build it too (browser file)
## QC-3 results (q1.py..q4.py)
- A1 SURVIVED: _leaks finds ZQXDRAWNQZX in all 3 exports of t-mapped and c-target; no left-out name.
- A2 SURVIVED: Kept/North/five/six/seven 0 on pages; North 6x once AREA added (teeth).
- A3 SURVIVED: JSON repeated -> 400 {"error": "a request field is repeated"}; form keeps first (4).
- A4 SURVIVED: capture equal by form and by api (target 4).
- A5: lsTargetPickForm -> /onepager-compare/target [('target','1')] (first option); lsTargetForm posts nothing when empty.
- A9 FELL: the page HAS legitimate <b> elements (12 on t-mapped) -> escaping oracle changed: every attr value / text chunk holding "Area &" must hold the WHOLE marks; attr names well-formed; no raw "<b>'s".
- oracle independence: the doors test types its own route->verb table (reading _FORM_ROUTES would follow mutant D1).
## Built (no-browser file, appended): item 5 doors [timeline|compare] + field-twice; 6(a) passive [31 states]; 6(b) by POST
- GREEN: "35 passed, 467 deselected in 9.62s"
- RED D1 (scratch/Z-b/mut/D1: /onepager-compare/target -> slack): "1 failed, 1 passed" (doors[compare])
- RED S1 (picker of every task; mut/S1): "11 failed, 21 passed" (passive c-unmapped..c-six-extras + by-POST test)
## Next: 6(d) escaping (mut E1 chip label unescaped), 6(e) cross-site GET (mut G1 _may_get always True); then browser file
- 6(d) escaping [file, edited record] + 6(e) cross-site GET: GREEN "3 passed"
  * oracle note: /api/state's DATA strings (layout.items.name, linkable.label) carry the marks raw — data the script sets as text; only `regions` (main, rail) are markup -> judged; data judged in the browser DOM (item 8). Not a finding.
  * record: 4 edits (label + target name in EACH slot's record part)
- RED E1 (chip label + target read-back unescaped; mut/E1): "2 failed" (file + record)
- RED G1 (_may_get answers every GET; mut/G1): "1 failed" (another_origin)
- whole no-browser file next to rerun at gate. NEXT: browser file (item 2 browser reader, 6(c) print, 8 views/keyboard/one-load)
- 10:5xZ writing tests/lodestar/test_lodestar_schedule_page_browser.py: reader-vs-browser [hand + 31 states] + mutation (reader posts disabled); print [31 x on/off]; views+DOM marks [31]; rings [31]; keyboard; one page load
- reader-vs-browser: opening EVERY details opened the handling drawer OVER the page (covered buttons, 30 s click timeouts) -> open only .ls-sched cards; probe scratch/Z-b/zf_covered_nojs.py over 31 states with cards open: NO covered button (not a finding)
- browser: hand-page reader "2 passed" (16 presses; mutation test names f1/f5 under a reader posting disabled controls); route note: intercepted navigation (204 OR abort) leaves Chromium on chrome-error -> page reloaded after each press; hand forms are GET (query compared)
- reader-vs-browser 3 states "4 passed in 16.23s"
- print [31 x on/off] GREEN "62 passed"
- RED P1 (brief's literal `.ls-sched{visibility:visible}`, mut/P1): "62 passed" -> the brief's mutant CANNOT reveal: `body.ls-app *{visibility:hidden}` (0,1,1) outranks `.ls-sched` (0,1,0). QC-3 fall recorded.
- RED P1b (`body.ls-app .ls-sched,body.ls-app .ls-sched *{visibility:visible}`, mut/P1b): "38 failed, 24 passed"
- views sweep [31 states x 4 views + dark no-js] GREEN (in the "every_view or focus_ring" run: all 31 view ids passed); DOM marks check: SVG attr names camelCase allowed
- rings: date inputs (#lsToday/#lsWinFrom/#lsWinTo) have 4 tab stops; the 4th (Chromium's calendar button) leaves the host with no :focus style (scratch/Z-b/zf_date_ring.py + q8.py: "['lsToday', 'none', '3px', 'none']") -> ZF-08 (note, pre-stage-C controls); test judges first stop: "31 passed in 20.78s"
- red in memory (scratch/Z-b/red_inmemory.py, log red_inmemory.log): rings stripped "missing 48 of 48"; card ink transparent "sweep failures 38"
- keyboard + target box [1440x900, 1152x720] + one-load: "4 passed in 9.35s"; RED K1 (auto select commits on every change; mut/K1): "AssertionError: an arrow key on an auto select made a step" "1 failed"
- one-load refactored (_session_loads + in-memory mutation test: schedule verbs out of API -> navigates): "2 passed"
- P2V-5 (scratch/Z-b/p_target_box.py): box top 1793 px before; 46 Tab presses from top; once focused it is scrolled into the window (435-465 of 900; 410-440 of 720) -> reachable without a wheel
## NEXT: whole browser file run; whole no-browser file; ruff; pictures; session-7 rows 26-55; regression
- whole browser file: "162 passed in 187.55s"; ruff fixed (E501 x2, SIM300) -> "All checks passed!" / "1717 files already formatted"
- pictures LOOKED at (7): c-mixed-held contrast, c-two-days-after-change console, t-crowded dark, c-six-extras dark no-js, c-restored dark, c-sched-empty-prior console (+ none other). Saw: crowded takeaway "400 activities on one slide" vs "285 tasks left off" and card "1 swimlanes" -> ZF-09 (scratch/Z-b/zf_crowded_headline.py); no-js slide frame is EMPTY with no sentence (ZF-10 note, likely pre-existing: UNVERIFIED for Excel); empty-slot buttons "Choose the PRIOR list" beside a schedule (stage F L-f, known)
- no-browser file + resolver: "510 passed in 32.45s"
- 11:0xZ regression started ONCE (log $B/notes/regress-Z.log)
## Session 7 rows 26-55 (my reading, with the test that decides)
26-32 law2 figures (units, calendars, recurring, pairing): UNVERIFIED (not run; their probes died with session 7's dir)
33 browser Find-on-page: still there (a browser feature, README); 34 POST surface: BOUNDED (6(b): one target call = one name on page, never in export); 35 GONE (doors + repeated JSON refused); 36 GONE but L-j limit (6(e)); 37 HELD+pinned (print 62); 38 GONE (escaping, E1 red); 39 GONE (Z-a ways out); 40 GONE (views test: no-js = dark only); 41 GONE (only action=clear; A7); 42 GONE (keyboard test, K1 red); 43 STILL THERE in part (ZF-05 data-ls-pick dead on empty pages); 44 UNVERIFIED by Z (S's tests); 45 GONE (Z-a stale); 46 UNVERIFIED by Z (S); 47/48/52/53 process/names: HELD; 49 UNVERIFIED (not measured); 50 GONE (Z-a census/ways out); 51 price stands (Z-a weight 2.036 s / 1.36 MB); 54 HELD (162 browser tests, page's own calls never refused); 55 GONE (Z-a c-mixed-held)
- REGRESSION (once, LODESTAR_PYTHON310 set; log notes/regress-Z.log): "4224 passed, 1 skipped, 2 deselected in 1482.19s (0:24:42)" (skip: LODESTAR_PRISTINE_SRC not set). No archive change; no src change.
## DONE — next step: hand back.
