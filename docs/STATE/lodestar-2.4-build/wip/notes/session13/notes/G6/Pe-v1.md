# Pe-v1 notes (started Wed Dec  9 00:19:15 UTC 2026)
- 00:19Z wt/Pe HEAD == H6 2668bf89 OK; status: only 3 untracked owned test files; diff --stat vs H6: empty (no tracked change).
- read: _COMMON-R5 whole, A179 rulings, A178 R-27..R-60 (R-58 twice), brief, 17 amendments, atk RETURN, STAGE-E-G5, Pe.md, Pe-RETURN.md.
- TODO: A177/A176 rulings skim; read 3 files whole; rerun; mutants; own probes LENS A.
- 00:30Z own runs: deck_render(reports) '8 passed in 18.17s'; deck_page '3 passed in 7.46s'; browser module default fonts '12 passed in 148.52s' (C4: 117 decks, 254 slides, 49960 texts)
- 00:36Z browser module CI fonts (fonts-ci3.conf) '12 passed in 173.99s'
- 00:40Z LENS A probe l1 timeline (own 150-row list, 5 lanes, marks lane+task+file, sentinel col G, 1 cross-slide link, clock 2028-03-15): CUI + UNCLASSIFIED: K3 [60,60,30]; seam==POLARIS blob==LODESTAR pages; painted==deck both pagers; sheets 3 both (Letter/A4 3); strips==marking, ONE source==typed line per program; pptx both 3 slides marked+sourced; L pdf 4 = K+annex, all marked+sourced; sentinel 0 everywhere (broad regex). PRODUCT CLEAN.
- 00:45Z LENS A probe l1 compare: CUI + UNCL: K3 [60,30,60]; all the same checks as timeline: PRODUCT CLEAN.
- 00:48Z builder mutants re-run in MY copies (scratch/Pe-v1/mut/<M>/src, diff from scratch/Pe/mut): MA1 A1[t,c] '2 failed, 6 passed'; MA2 A2[t,c] '2 failed, 6 passed'; MA3 A3[pptx,pdf] '2 failed, 6 passed'; MB1 B1x3 '3 failed'; MB2 B1x3 '3 failed'. Browser mutants running.
- (clock note: times above written as ~00:40-00:48Z were estimates; date -u at this line printed below)
- MC1 (my copy) -> C1[timeline],[compare] '2 failed, 10 deselected' (line 386 painted keys). MC2..MC4b running (scratch/Pe-v1/mut/browser.out).
- own mutants prepared: V1 = lodestar_studio.js paintMarks writes the CUI text always (ignores an UNCLASSIFIED session) ; V2 = the studio's no-slide print gets the two strips + the source line its own code already inserts (the 'LAW 1 fix that adds strips' R-58(2) protects).
Wed Dec  9 00:29:09 UTC 2026
- MC2 C2 lodestar-x4 '4 failed, 4 passed'; MC3 C2 '8 failed' (polaris names timeline-005 page 2); MC4b C4 '1 failed' (15 faults). All builder mutants RED BY NAME in my copies.
- V1 (paintMarks -> CUI text always) vs C1+C3: '3 passed, 9 deselected' SURVIVES; probe l1 on V1 copy: timeline-UNCL LODESTAR sheets 1-3 strips 'Controlled Unclassified Information • CUI' (POLARIS² right). No test reading .ls-print-mark sets an UNCLASSIFIED session (grep: progress_page 0, deck_browser 0, studio_browser print tests K=1 CUI). => LAW 1 guard survivor (C1 has no UNCLASSIFIED case).
- V2 (no-slide print gets both strips via a zone + the source-line code already there) vs C3: '1 passed' and probe v2: strips visible x2 CUI, sources [] (state source None at no slide), 1 sheet => C3 does NOT false-red on a strips-adding LAW 1 fix. My concern REFUTED.
- V3 (sf-themes.css: every POLARIS² slide text but op-label-in/op-date-in at fill-opacity .06) vs C2[polaris-console]: '1 passed'; probe v3: 136 of 152 slide texts at 0.06 (title, labels, lane names, dates, legend) => C2's POLARIS² half judges inside-bar texts only (pps._INSIDE_INK) while its docstrings claim every text. TEETH+TEXT, not LAW1/NUMBERS -> backlog.
- alt.py: A2's SPELLINGS miss the pptx alt-text spelling S1&lt;b&gt;&amp;\&quot;' : twin pptx with its drawn runs blanked still holds 8 alt-text sentinels, A._found -> []. TEETH on a LAW 1 guard.
- attr.py: C1's _sentinel_in DOES see an attribute spelling (Chrome escapes < > in attributes): concern refuted for C.
- gate: ruff check 'All checks passed!'; format '2157 files already formatted'; bandit exit 0; browser_resolver '5 passed'; .chromium.launch( in 76 test files, of the 3 new only tests/web/test_onepager_deck_render.py; no playwright/chromium text in the other two (grep).
- QC-2 text: B's 'Text1 / Flag1 / 2026-09-01' TRUE (cc.LANE=ext:TEXT1, cc.FLAG=ext:FLAG1, PAIR_CLOCK 2026-09-01); C's TEMPLATE_HEADER+Owner true; ONEPAGER_COLUMNS=6 so 'Owner (col G) is read by no door' TRUE.
  C3 docstring 'no task, swimlane, file name or date of the list' — `words` holds names, lanes, file only: no date checked (TEXT on a LAW 1 pin).
- musthold (one at a time): record_2_2 '22 passed'; deck_exports '30 passed'; deck_studio '13 passed'; restore_api '15 passed'; rest running.
- VERDICT forming: FIX-NEEDED — D1 LAW 1 guard survivor V1 (no UNCLASSIFIED case in C1); D2 A2 SPELLINGS blind to pptx alt-text; D3 TEXT C3 'date'. Backlog: C2 POLARIS² contrast inside-bar only (V3 survives) + docstring overclaim.
- musthold done: deck_layout 23, web deck_page 19, lodestar_server 197, lodestar deck_browser 13; the 3 files together '23 passed in 143.99s'. No background run alive. RETURN written 00:45:03Z.
