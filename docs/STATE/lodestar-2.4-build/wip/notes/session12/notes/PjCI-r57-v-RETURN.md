# PjCI-r57-v RETURN — FIX-NEEDED (TEXT only: one docstring count; product and teeth hold)
W = wt/PjCI at d5935f66 plus uncommitted changes; W NOT edited. Scratch: scratch/PjCI-r57-v/. Notes: notes/PjCI-r57-v.md. CI fonts = scratch/PjCI-fix/fc/fonts-ci.conf.

(1) DIFF: `git diff --stat d5935f66` = onepager.js (+3), onepager_compare.js (+3), tests/web/test_onepager_deck_browser.py only; every changed line read.
  - JS: P1's observer line + a 2-line R-57 comment after the fonts.ready refit. Observes {childList, subtree, characterData}, NOT attributes; squeeze() only calls remove/setAttribute.
  - COUNTER (scratch copy of W, __fitN/__obsN): fitAll runs a bounded number of times, then stops. timeline-005: en 3, still 3 after 2.5 s, 10 at the end; es 13. compare-039: en 4, es 6.
  - TEETH: mutant adding `attributes:true` hangs the page (wait_for_selector times out after 30 s) = the self-trigger loop.
(2) UNTRANSLATED, UNCHANGED (English, 0 translate requests). probe_v.py serves d5935f66's js (git show) or W's js by page.route, asserting each was served.
  - Compared #opHost / #opcHost outerHTML at: first rendered frame (rAF hook), after fonts.ready, after a pick (rings [1,0]), after Next, after Prev.
  - IDENTICAL for timeline-008, compare-039, timeline-005 (K2), compare-068 (K3): default fonts 1500 px; CI fonts 1500 and 1700 px.
  - Caveat: all of those hold 0 texts, so the refit does nothing there.
  - NON-VACUOUS: cap:compare:full-width:5 (built as the name-cap test builds it), CI fonts 1700 px, holds 2 texts; IDENTICAL at first frame, after fonts.ready, after the pick.
  - TEETH: mutant observer refitting to cell - 1 differs at every point (held 2→7, 0→6).
(3) TRANSLATED (es + stub, CI fonts; probe_tr.py): every screen slide via the pager; sheets after beforeprint, off-screen and under print media.
  - d5935f66's js, past the viewBox: screen timeline-005 s1 3 (max 16.1 units), compare-039 1 (10.75), timeline-008 1 (10.37); sheets printed at once: timeline-005 sheet 2 has 2 (8.55), compare-039 1 (10.46).
  - W's js: 0 on every screen slide and every sheet, both pages, compare-068 K3 included.
  - Caveat: printed after visiting every slide, sheets show 0 under old js too (translator memo answers); only print-at-once separates old from new.
(4) TEETH (test file md5 b775c7d9…, unchanged). Mutants on scratch copies of src; import path checked to point at the copy.
  - Observer removed, CI fonts: new test red by name (timeline-005 s1 op-label 3.76 'past the slide'); translator test red (2 of 157, 13.36).
  - Only Compare unfixed: red by name (compare-039 op-legend-text 10.75).
  - Sheet holds every text, default fonts: all 10 _held_alike tests red by name 'held apart'.
  - Default fonts, observer removed: both translator tests PASS, so their teeth are on CI's font set only (as r57 recorded).
(5) RUNS IN W: test_onepager_deck_browser.py default fonts 58 passed (122 s), CI fonts 58 passed (130 s); page_space_browser default fonts 44 passed (422 s).
  ruff check . clean; ruff format --check . 2125 formatted; node --check passes on every static/*.js.

DEFECT
- TEXT: the new test's docstring says "red first on CI's font set … the Timeline's slide 1 three labels past".
  - The test's own red run lists ONE text (op-label 3.763): 3 of 3 of my mutant runs, and r57's red_both_ci.log.
  - "Three" is the probes' count (16.1 / 9.39 / 3.76).
  - Fix: "a label past (3.76 units; three in the probe)" or "a label past".

RECORDS (no ruling needed)
- Installer lockstep test RED, naming exactly onepager.js + onepager_compare.js "content drifted": rebuild the wheel and installers before the commit.
- LODESTAR: build_lodestar.py --check current. lodestar_slide.js has its own fit (fonts.ready only), but LODESTAR pages are lang=en translate="no" and load no translate.js, so R-57 does not apply there.
- UNVERIFIED: CI itself (Chrome 159 and the runner's exact fonts).
