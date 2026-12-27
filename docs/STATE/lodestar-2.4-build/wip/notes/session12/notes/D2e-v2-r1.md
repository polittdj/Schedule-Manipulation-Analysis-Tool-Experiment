# D2e-v2-r1 notes (independent verifier, Opus 5.5) — started Tue Dec  8 10:24:38 UTC 2026
- HEAD == H5 7c0fed12 checked; 11 M + 1 ??; import under worktree printed.
- md5 of 12 changed files saved scratch/D2e-v2-r1/out/md5_start.txt
- 10:30Z read all inputs (common R4, rulings A176-A178 incl R-54, brief, addendum, ATK/ATK2/critics/Ps, builder + all verifier/fixer RETURNs). Read every changed line (src diff, 7 test diffs, progress_page whole).
- MY PAIR (scratch probes/mylib.py, own MSPDI writer): jobs 1..100 lane Alpha (<=60) / Beta; start W[u%8] May 2026, 4 workdays; CURRENT slips u%4==0 a day;
  u%5: 60 % + Stop end of 2nd workday; else u%7: 100 %; else u%9: 30 % NO Stop; else 0. 120 milestone 100 % (Alpha), 150 flagged SUMMARY 100 % (Beta, unlinked),
  300 target "Handoff ZQ" (Beta) FS after 1..100 + 120. Text2 Phase selected (current), Text3 sentinel Q7<i>&"' unselected. uid 13 named with five marks.
- BY HAND (before any run): items 103 (102 unflagged); spans 20 + 12 (7,14,21,28,42,49,56,63,77,84,91,98) = 32; marks 20; runs 100+120+target = 102 (101 unflagged);
  summary/milestone/target/u%9: no span. lanes Alpha 61, Beta 42 (41). parts: u5 k=279//162=1 of 3 -> .333333; u20 (slipped) 1125//306=3 of 6 -> .5; u40 369//210=1 of 4 -> .25.
- p_pair.py (BUILD, clock 2026-07-21, data date 2026-05-12): K 2; per page [(59,59,18,11),(44,43,14,9)] == membership by MY rule; unflagged [(59,59,18,11),(43,42,14,9)];
  totals 103/102/32/20 (102/101/32/20) == hand; parts u5 .3333 u20 .5 u40 .25 u7 1.0 == hand; pptx names per slide == ; pdf blocks per page ==; restore pptx+pdf pages equal, slack (300,T,T);
  state==boot==routes' source= == typed "…103 rows…"; no sentinel in exports (my first 'Q7' hit was random zip bytes: refined forms 0); target name only when flagged. BAD [].
- HAND for windows (my pair): 2026-05-11..31 -> 75 jobs (u%8 in 2..7) + 120 + 150 + 300 = 78; 2026-05-18..29 -> 12 (u%8==7) + 150 + 300 = 14.
- 10:40Z p_browser.py (BUILD, Chromium, my pair): screen through the pager per slide (dark + bright) == membership by MY rule, runs == page's, "Slide k of 2"; print: 2 sheets,
  ONE line each == state == routes' source=, strips x2, kids [mark, host, source, mark], ink rgb(56,70,88), pdf Letter 2 / A4 2; unflagged: name on no slide/sheet. BAD [].
  B window 05-11..31: K 2, 78 rows (hand 78), line "78 rows" on every sheet == routes; window 05-18..29: K 1, 14 (hand 14), sheet facts (14,13,2,0) == hand (u7, u63 whole; u15/55/95 cut by window).
  E (Timeline, my file): K 1 window 14 items; mid 'window' demo the preview has 1 item, sheet line "1 items" == preview answer; after stop "14 items". Deck (103, K 2) mid-demo: sheets = state pages, line "103 items".
  C ONE item (one.xml, 1 items) and D five-marks name via multipart (quote escaped) — arrives whole; innerHTML escaped, b 0. BAD [].
  NOTE: runDemo('window') on Compare switches to the Timeline (empty there) and runs on the EXAMPLE: print gives 0 zones (known, v1-r2).
- p_bytes.py: 15 of my sessions x pptx/pdf/xlsx, H5 copy (git archive) vs build: "exports 45 MOVED 0 BAD 0"; handed (source, marking, product) identical H5 vs build; state==boot==handed; no line says the data date.
- GATE 10:33Z: ruff "All checks passed!"; format "2069 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0; node --check exit 0; .catch( 0 (H5 0); launch/playwright text in painters_render 0.
- painters_render ALONE "62 passed in 35.12s"; deck_studio + studio_api + schedule_card + record_2_2 "86 passed in 94.35s" (18 digests + tripwire inside).
- p_line.py: W5 TRUE on MY pair, flagged/unflagged x show/change/window/change-off/show-off: wrong 0 (summary 150 has no value in the table and no run; milestone 120 has both).
- TEXT DEFECT FOUND: progress_page.py:763 docstring "under a date window that leaves most of it off" — the window keeps 65 of 121 (the test asserts 65): 56 off, 46 %: NOT most.
  python: "kept 65, left off 56 -> most left off? False". Hand: PRIOR ends >= 16th when i%10 in 5..9 (60), CURRENT +4 (24,54,84,114), target 1 = 65.
- 10:50Z running progress_page, studio_browser, deck_browser (bg, one at a time).
- (times above at "10:40Z/10:50Z" were my estimates; real clock 10:37Z at the browser run) progress_page "79 passed in 109.24s"; studio_browser "80 passed in 77.99s"; deck_browser "13 passed in 34.59s".
- MY MUTANT MD (scratch/D2e-v2-r1/mut, js printedSource: while a demo runs print the LAST preview's line, lastPreview var): probes/p_late.py (Timeline, my file, window -> K1 14 items,
  print at 6.5 s of the 'window' demo — the demo has repainted the committed slide at 6.0 s and stops at 7.2 s): BUILD "sheet [...14 items...] RESULT OK"; MUTANT "sheet ['...2 items...'] RESULT WRONG"
  (the sheet shows 14 items and says 2). Suite on the mutant: progress_page + studio_browser -k "preview or print or sheet or demo" -> "54 passed, 105 deselected" (only those files print mid-demo; deck_browser runs no demo print). SURVIVES -> TEETH defect.
- 10:50Z must-hold set running in bg (words+hygiene+onepager_source+server; painters+progress_oracle; lodestar page_space_browser; pyz+installer).
- 10:53Z RETURN written: FIX-NEEDED (TEETH MD survivor; TEXT :763 'most').
