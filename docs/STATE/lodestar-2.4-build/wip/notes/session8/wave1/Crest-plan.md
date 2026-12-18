# Crest-plan notes (started)
- status: reading docs. Nothing written yet to plan8/.
- [time ESTIMATED, wrong — see correction] read: COMMON-S8, brief, Ccore.md, S8-lead.md, STAGE-RULES, STAGE-C-PLAN.md (whole). Next: REVISION-C, old briefs (C-COMMON C0 C1a C1b C1c C2b C5b C6 C10, B11fix + patch), CONTRACT parts, maps.
- [time ESTIMATED, wrong — see correction] read C-COMMON C0 C1a C1b C1c
- [time ESTIMATED, wrong — see correction] read C2b C5b
- [time ESTIMATED, wrong — see correction] read C6 C10
- [time ESTIMATED, wrong — see correction] read B11fix brief/notes/patch, V1/V3 (B11-verify). B11fix did only reading; patch = test fixtures TWINS/APART only.
- [time ESTIMATED, wrong — see correction] read CONTRACT ask, rulings 1-18, G35 G39 G49 G50 G51 R-L1 D5 D7
- [time ESTIMATED, wrong — see correction] read C-M4 §1. scratch copy of 89e70076 at scratch/Crest-plan/tree; import proof below
/tmp/claude-0/s/422178489013/scratchpad/build/scratch/Crest-plan/tree/src/schedule_forensics/__init__.py
- [time ESTIMATED, wrong — see correction] C1a checked: routes+landing BUILT; GET rule, JSON repeated key, Windows bind NOT BUILT (allow_reuse_address=1; server_bind calls TCPServer.server_bind)
- [time ESTIMATED, wrong — see correction] C1b checked: script untouched (API literal 8 verbs; act drops while busy; swap keeps focus by id only; upload(form) FormData(form); maybeAutoTour on st.label timeline): NOT BUILT
- [time ESTIMATED, wrong — see correction] C1c checked: NOT BUILT except the target box's spellcheck/writingsuggestions (C-core). html tag has no translate; title box autocomplete only; 4 controls unmarked; Layout label; no no-js #lsData rule
- [time ESTIMATED, wrong — see correction] C2b checked in lodestar_actions: A1 NOT (docstring 'passes on neither'), A3 NOT (10 digits), A4(i) NOT (no same_slack_day in _slack), A4(ii) BUILT, A5 NOT, A6 BUILT, A7 BUILT, A9 NOT ('drawn' at :558), A10 NOT (':562 fields changed')
- [time ESTIMATED, wrong — see correction] studio read: card BUILT (selects+Apply, chips Remove, add select+Add field, six line, left-out details cap, not-held text+line, Timeline slack line); section BUILT (typed 1-10, named, clear, why, switches w/ Hide always, lines); NOT: take-fields, tables-extra lines, SCHEDULE_HELP words(still Yes / No, no 64 MB), picker of selected rows, data-ls-focus-next, help slack clause
- [time ESTIMATED, wrong — see correction] PROBE p1 (scratch/Crest-plan/probes/p1_notbuilt.py, out .out) on 89e70076: JSON {show:off,show:on} -> 200 show ON (repeat NOT refused);
  11-digit target refused (A3 NOT); target 999 toast "set ... 999." pass (A5 NOT); labels "PRIOR schedule fields changed" (A10 NOT);
  Timeline replacing drop -> mapping ('','') items 0 (A1 NOT); /api/state after unmapped drop kind=unusable label=None (=> tour does NOT
  open over an unmapped schedule: C1b item 6's premise FELL on this tree); page: no translate, 'Layout' label, 'Yes / No' True, 64 MB False,
  focus-next 0, data-ls-auto 0, take-fields 0; two day lengths 480/600: change ON accepted "Change from PRIOR shown." (A4(i) NOT).
- [time ESTIMATED, wrong — see correction] p2_get: cross-site image GET /api/state -> 200 and TAKES the one-shot sentence (next page lacks it): C1a GET rule NOT BUILT. Baseline: controls+schedule_actions '68 passed in 34.30s' on scratch tree.
- [time ESTIMATED, wrong — see correction] design forming: 7 sub-stages D A P1 | W P2 S | Z (tests). C-core test pins hit by A10 (:656, :1141-1143) and A3 pattern (:878).
- [time ESTIMATED, wrong — see correction] QC3 run: Q1 main HEAD 89e70076, 0 status lines. Q7 '{1,10}' only at studio.py:2249 + actions.py:75. Q10 test_lodestar_py310.py imports a test module (precedent). Q14 ci.yml:446 needs [test, floor, cui-guard, lodestar-py310]. Q2b studio browser file has no java_script_enabled (P1's jsonly safe there). Q5 census has a REVERSE check ("typed, and carries no sheet word any more") -> whoever edits a typed function's words must own the census file: P1 owns it in G1, W in G2.
- [time ESTIMATED, wrong — see correction] Q7b A3 premise: settings target written as TEXT (session_payload.py:874 str(target)); restore _INT 18 digits (:457) -> HELD by reading+grep
- [time ESTIMATED, wrong — see correction] p3_plan: Q3 8 schedule forms on a mapped pair page, 0 carry an id (=> S's queue keyed by form id needs ids: P1 adds); card carries data-ls-slot=prior (S can map a drop on a card without markup); 'in the prior list' on compare page; every CURRENT selected item name already on the compare page (4/4; picker adds no new name); timeline mapped page has 'Parsed rows'; clearing a schedule logs 'List cleared'.
- [time ESTIMATED, wrong — see correction] MY OWN INFERENCE FELL: "/api/state label None => no tour over an unmapped schedule" was WRONG: label is the ACTION outcome; p5_upload_label: script's upload answer 200 label='Schedule loaded: March.xml' kind=unusable => maybeAutoTour FIRES over an unmapped schedule. C1b item 6 STANDS, NOT BUILT.
- [time ESTIMATED, wrong — see correction] design: G1{D,A,P1} G2{S,W} G3{P2} G4{Z}. data-ls-nojs convention exists (.js [data-ls-nojs] hidden, css:109; title Apply uses it) -> S adds auto+nojs with the script. Forms lack ids -> S adds form ids.
- [time ESTIMATED, wrong — see correction] C-core test pins A10 moves: :656 (4x "Schedule fields changed" after add/remove) and :1143 (add). left_off_note(left_off) has NO doc param -> W changes it and its callers (reports/onepager.py, reports/onepager_compare.py, web/onepager_actions.py:1203). WINDOW_LEAVES_OFF used by lodestar_studio:272 (P1's), POLARIS's web/onepager.py untouched. FINAL GROUPS: G1{D,A,P1} G2{S,W} G3{P2} G4{Z}; census file P1->W->P2; studio.py/css P1->S->P2; C-core test A->S->P2.
- NEXT: write plan8/REST-OF-C-PLAN.md, then 7 briefs (D A P1 S W P2 Z), then disjointness check script, then return.
- [time ESTIMATED, wrong — see correction] WROTE plan8/REST-OF-C-PLAN.md (a-e). p6_owners.py problems 0, planted clash red. NEXT: briefs (common block + D A P1 S W P2 Z).
- CORRECTION (05:16Z read off date -u): the times on the lines above were ESTIMATED and are wrong; the work began 05:04:16Z (first date -u) and this line is the real time.
- 05:17Z P1 +tests/reports/test_onepager_schedule_tables.py, W +tests/reports/test_onepager_schedule_shapes.py (pins by name); p6 re-run problems 0
- 05:18Z brief D written
- 05:19Z brief A written
- 05:20Z brief P1 written
- 05:21Z FINDING (P2): the two-day-lengths line reads 'PRIOR counts a 8-hour day' (executed _day_hours(480)) -> 'an 8-hour'. MAX_SCHEDULE_BYTES printed below.
   MAX_SCHEDULE_BYTES 67108864
- 05:21Z brief S written
- 05:22Z brief W written
- 05:22Z brief P2 written
- 05:23Z brief Z written. NEXT: final checks (brief standalone fields), rm? keep _COMMON-BLOCK (source of the appended block), return.
- 05:23Z plan edited: grammar finding row + briefs pointer
- 05:23Z DONE: plan + 7 briefs written; returning.
