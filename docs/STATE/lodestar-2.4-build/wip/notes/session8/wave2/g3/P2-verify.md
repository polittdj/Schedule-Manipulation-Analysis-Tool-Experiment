# P2-verify notes (started 09:18Z)
- ownership: git status --short of wt/P2: lodestar.pyz, lodestar_studio.py, lodestar_studio.css, schedule_words.py, schedule_controls.py, NEW schedule_card.py, schedule_card_browser.py -> all OWNED. PASS.
- copies: scratch/P2-verify/built (cp of wt), pristine (archive 2a4c032f). imports proven.
## next: Law 1 (a)(b)(c)
## Law 1 probe (probes/law1.py on built) — DONE
- picker offers == CURRENT items [1,2,3,4,10]; 10 = FLAGGED summary sentinel (selected by select(), drawn, in exports) -> not a defect.
- UNFLAGGED / TITLE / unflagged-summary sentinel: nowhere (pages, /api/state, log) in mapped state. INACTIVE + LEFT_NAME on page + /api/state only (left-out list, pre-existing).
- toasts: UIDs only. log labels: "Driving-slack target: Unique ID n". no-store on every /api call.
- exports compare pptx/pdf/xlsx: no picker label, no "Use this task", no "N — name" label, no sentinel. Timeline exports 422 (no doc).
- state A (take offered): CURRENT's Text2 alias sentinel in page + /api/state (/api carries page regions; pristine too? TODO) ; compare xlsx 200 carries no CURPH.
- NOTE: target typed 7/8/0/5/9 (not in items): picker body shows target '1' (first option selected by browser) — picker displays a task that is not the target.
## red/green: card pristine "14 failed, 7 passed" (reasons all the named ones); built card+controls+census "182 passed"; pristine controls+census "4 failed, 157 passed" (moved pins).
## Mutants (scratch mut/, probes/mutate.py; card C, controls K, census W)
- M1 picker from schedule.tasks -> 1 failed test_the_picker_lists_only... KILLED
- M2 picker from PRIOR -> picker + swap-reason KILLED
- M3 PICK_CAP 301 -> cap test KILLED
- M4 drop `not taken.lane` guard -> 72 passed SURVIVED; reachable (probes/partial.py): CURRENT lacks Text1, own lane chosen, include "" -> mutant offers take form {'slot':'current','lane':'','include':'','extra1':''} (would clear its lane); built: [] . GAP
- M5 take sends theirs -> take_fields_is_not_offered KILLED
- M6 unpaired count from theirs -> tables test KILLED
- M7 vowel only "8" -> 21 passed SURVIVED: _day_hours(660) "a 11-hour" vs built "an 11-hour" (probes/m12.py). GAP (small)
- M8 {1,17} -> 2 failed KILLED; M9 caption always tasks -> 2 failed KILLED; M10 lead not replaced -> KILLED; M11 picker data-ls-auto -> KILLED
- M12 take labels from OTHER file -> 72 passed SURVIVED: built "extra fields: ZQXCURPHASEQZX (Text2)", mutant "extra fields: Phase (Text2)". GAP (Law-1 item 1's "labels in THIS file")
## next: gate re-run (must-hold), browser files, pyz rebuild, renders (<=4)
## Gate on built copy
- must-hold 7 files incl tripwire record_2_2: "140 passed in 12.71s" (+card 21 = builder's 161)
- card_browser+hygiene_browser+frame_browser: "67 passed in 23.37s"; studio_browser "79 passed in 65.83s"
- pristine card_browser: AA x4 "the sweep judged no such state", focus x2 missing, print x2 on_screen missing, caption x4 (1168,1074,93)/(1168,786,381)/"Compared rows"
- ruff check/format (wt read-only, --no-cache): "All checks passed!" / "1710 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0
- pyz rebuilt in my copy: "wrote lodestar/LODESTAR.pyz (1,722,379 bytes, 59 members)" == wt's pyz byte for byte; pyz tests (after copying .githooks/pre-commit in: env of my copy) ; py310 "11 passed"
## Renders/measure (09:31Z) probes/render_v.py, shots/ — LOOKED AT 2
- SSI /api/target 200 119664 B 0.061 s no-store; page 134939 B; picker 14 == items 14 of 2126 tasks; uids outside items []
- target box on load: box_top 1921 in rail lsRail 3895/741 (1440x900) and 3895/561 (1152x720): NOT reachable without scroll
- 1152x720 after scroll: box top 154 h30, picker w287 — PAINTED (looked: v-ssi-dark-1152x720.png). builder's blank was timing.
- SSI target 152 not in CURRENT items; picker selected [] first option 5538 -> picker shows 5538 while target is 152 (P2V-4)
- take-fields scripting off Dark (looked: v-take-noscript.png): button + labels line, marks as text.
- print teeth: tree _PRINTED [] ; in-memory print rule making all visible -> 3 texts named. teeth OK.
- /api/state carries CURRENT's Text2 alias in state A on PRISTINE too (probes/stateA.py) -> pre-existing, not P2.
- W's density sentence confirmed: "... 115 are drawn, in 115 rows across 1 swimlanes." (probes/density.py)
- 3.10 builder probe re-run on MY rebuilt pyz: picker ['1'..'5'], picked 3, pages 200, restored 200.
## VERDICT PASS-WITH-ISSUES: gaps M4, M12, M7 survivors; P2V-4 picker/target mismatch; notes reachability, W words.
