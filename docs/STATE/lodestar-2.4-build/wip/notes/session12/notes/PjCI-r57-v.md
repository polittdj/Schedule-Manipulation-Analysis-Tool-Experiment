# PjCI-r57-v notes
- (1) diff --stat d5935f66: exactly onepager.js (+3), onepager_compare.js (+3), tests/web/test_onepager_deck_browser.py. src lines = P1's line + 2-line R-57 comment, after fonts.ready line; observe(svg,{childList,subtree,characterData}) - no attributes. squeeze() only remove/setAttribute.
- COUNTER (scratch cnt/ = W + window.__fitN/__obsN), default fonts 1500: timeline-005 en fit/obs 3/1 after fonts, still 3/1 2.5 s later; end 10/4 stable; es 4/2 -> 13/7 stable. compare-039 en 3/1 -> 4/2 (pick) stable; es 4/2 -> 6/4 stable. Bounded.
- TEETH of the counter claim: mutant cnt_attr (attributes:true added) -> page hangs (wait_for_selector timeout 30 s) = self-retrigger loop; real code bounded.
- (2) DOM probe (probe_v.py dom; OLD = git show d5935f66 js, NEW = W js, both served by page.route regex /static/<name>(?v=..)$, served-count asserted >=1), default fonts, 1500x950, English, 0 translate requests: timeline-008, compare-039, timeline-005 (K2), compare-068 (K3): outerHTML IDENTICAL at first rendered frame (rAF hook), after fonts.ready, after a pick (rings [1,0]), after Next, after Prev. BUT held (text[textLength]) = 0 everywhere -> refit a no-op here.
- (2) CI fonts (fonts-ci.conf) 1500 and 1700: same 4 cases -> IDENTICAL at all 5 points, held 0 (vacuous). Non-vacuous case built as the name-cap test builds it: cap:compare:full-width:5 (CI fonts, 1700) holds 2 texts (textLength) -> IDENTICAL first/fonts/pick. cap:compare:latin:130 (K3) and cap:timeline:latin:5 identical, held 0.
- TEETH of the DOM probe: mutant "mut" (observer refits to cell-1): differs on cap:compare:full-width:5 AND timeline-008 at first/fonts/pick (held 2->7, 0->6).
- static: ruff check . clean; ruff format --check . 2125 formatted; node --check every static/*.js OK.
- (3) probe_tr.py (es + stub, CI fonts, 1500, OLD vs NEW via route; every slide via pager then beforeprint): SCREEN OLD past viewBox: timeline-005 s1 3 (16.1), s2 2 (8.29); compare-039 1 (10.75); timeline-008 1 (10.37); compare-068 0/0/0. NEW: 0 everywhere. Sheets after visiting all slides: 0 in BOTH (memo hits -> vacuous for sheets) -> added a print-first pass.
- (3) print-first pass (fresh context, beforeprint at once): OLD sheets past viewBox: timeline-005 sheet2 2 (7.97 offscreen / 8.55 print media), compare-039 sheet 1 (10.44/10.46); screen OLD timeline-005 3 (16.1), compare-039 1 (10.75), timeline-008 1 (10.37). NEW: 0 on every screen slide and every sheet (offscreen + print media), 4 cases incl. K3 compare. OLD red / NEW green.
- (4) test file md5 b775c7d91ecf6b5fa6838aa372b9b6a2. Mutant src copies (scratch MA/MB/MC, import path verified = scratch):
  MA observer removed (= d5935f66 js), CI fonts: new test RED by name (timeline-005 s1 op-label 3.76 'past the slide'); translator test RED (1,'texts run off the slide',2,'of',157,13.36).
  MC compare unfixed, CI fonts: new test RED by name (compare-039 op-legend-text 10.75); translator test green.
  MB sheet holds every text (on W js), default fonts: 10/10 _held_alike tests RED by name 'held apart' (5 print_gives_every_slide + 5 name_cap).
- MA under DEFAULT fonts: both translator tests PASS (no teeth off CI's font set; matches r57's record).
- TEXT: new test's docstring says red first with "the Timeline's slide 1 three labels past"; the test's own red runs (mine on MA, r57's red_both_ci.log) list ONE (op-label 3.763). Three is the probe's count (16.1/9.39/3.76), not the test's.
- LODESTAR: build_lodestar.py --check current (1,848,003 bytes); lodestar_slide.js has its own squeeze/fitAll + fonts.ready only, but LODESTAR pages are lang=en translate="no" and load no translate.js (lodestar_shell.py) -> R-57 n/a there.
- (5) whole deck file W: default fonts 58 passed (122 s); CI fonts 58 passed (130 s).
- (5) page_space_browser default fonts: 44 passed (422 s).
- MA red repeated 3x (CI fonts): timeline always ONE op-label 3.763 -> docstring's "three labels" is not the test's observation (stable).
- installer lockstep test: RED naming exactly onepager.js + onepager_compare.js "content drifted" -> wheel + installers rebuild owed before commit (r57's record confirmed).
- test file md5 unchanged at end (b775c7d9...); W diff stat unchanged (3 files, +118/-10). No edits to W.
