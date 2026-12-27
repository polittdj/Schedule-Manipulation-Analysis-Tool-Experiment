# HOT-RV1C — third re-verifier, loop 1, POLARIS print hotfix (lead A182, R-125). Started 2026-12-11 11:42Z
Read WHOLE: _COMMON-S16, STAGE-RULES, A182 R-104/R-112/R-116/R-119/R-122/R-125, lanes/HOT.md, HOT-FIX1B(.md,-RETURN), HOT-RV1B(.md,-RETURN).
NOT read whole: LEAD-RULINGS-A181 (R-74..R-100; this tree is POLARIS on main; A182 wins) — named here, not claimed.
Import trap: T/src/schedule_forensics/__init__.py (proved 11:43Z).
## QC-3 (assumptions, each attacked)
A1 T's tracked change since the pre-carry tree = the fixer's patch exactly (no extra) -> HOLDS: diff of RV1B's mut/_base (tar of
   pre-carry T, printguard 0 'beforeprint', base.css + chartframe.js cmp-identical to T) vs T = 4 files; the +/- lines sorted
   equal RP1-printguard.patch's (IDENTICAL-CHANGED-LINES). Removed lines: only floor 202 -> 205 (ci.yml x2, MIN_PASSED) and the
   printguard header sentence. T cmp-identical to RV1B's P on all 8 changed files.
A2 the reset fixes the scroll clip in the real dialog on T itself (not a copy) -> dialog batch C1.
A3 the guard / scripting-off one-sheet print unchanged -> C1.
A4 the old mutants still red with the new printguard (printguard changed => base.css mutants re-run on a copy of T) -> (d).
## log
- 11:44-11:51Z (b)(c) dialog batch C1 (scratch/HOT-RV1C/outC1*, RV1B's drvM.py = full Chromium headed under xvfb, R-104 flags;
  server 8961 = T (serves printguard with 2 'beforeprint'), 8962 = C = RV1B's mut/_base, the PRE-CARRY tree (0)). Two readers
  (V1's rd.py via ana.py, RV1B's myrd.py) AGREE on all 23 runs:
  T, every sheet marked top AND bottom (nt - nb -): /analysis at rest Size 100 % scrolled 1380 Letter None (window.print, Ctrl+P),
  Minimum+hf, Default (n 13); A4 scrolled 400 None Ctrl+P; full screen (fs True) Size 175 % Letter None (both routes), Min+hf,
  Default; 175 % A4 None; 150 % A4 None (both routes), Min+hf, Default; 150 % Letter None Ctrl+P; /help scrolled 3000 None (n 26)
  and Min+hf Ctrl+P (n 27). The scroll is given back after the print (sy_after 1380 / 1056 / 400 / 3000).
  (c) guard (noUAD) /analysis scrolled 1380 and /help scrolled 3000 Ctrl+P; scripting off /help and /analysis + wheel 1500:
  ONE sheet each, CONTROLLED at y 57.5 and 190.2 pt in the flow, the Edge / Chrome notice between (pdftotext). (nojs: the
  wheel's scroll itself is unreadable with JS off: UNVERIFIED, moot: one sheet.)
  RED CONTROL (reader teeth): C rest scrolled 1380 None and C fs 175 % None: nb 1..12 (both readers) -> A2, A3 HOLD.
  Proxy: 20 refused connects to www.google.com from the FULL Chromium (R-98's known source), not POLARIS.
- 11:51Z (d) CI-wiring mutants (mutci.py = RV1B's, floor 205; + v-floor-stale-202, v-floor-or-true): c0 7 passed; every mutant
  RED BY NAME (rvCollectOnly, v-collect-only, rvAddopts, v-addopts-job-env, v-addopts-export -> runs_the_tests_it_collects;
  rvGrepNever, v-grep-F -> skip_check_matches; v-floor-low/-removed/head-not-tail/stale-202/or-true -> fails_unless_enough_tests_passed).
  hunt -o addopts / --override-ini: survive the guard (known NOTE, RV1B: the job's floor fails them closed).
- 11:52Z chain.sh launched: gate on T (17 files one per run, statics, node, yaml) then runmut.py (17 src mutants on copies of
  a tar copy of T: mut/_base, cmp-identical on the 7 lane files).
- (a) NOTE/TEXT: docs/adr/0566 line 36 still says printguard.js "reads nothing of the page" — now false (it reads the scroll);
  ADR-0568 / the lead's close-out amends it (docs are not the lane's). The new IIFE's comment says the clip is on "EVERY
  sheet" for a scrolled page: FIX1B measured /help scrolled 3000 NOT clipped on T-pre-carry — the clip is page-dependent; the
  comment over-generalises the trigger (harmless to the fix: no scroll -> no clip).
- 12:01Z (e) GATE on T (scratch/HOT-RV1C/gate/summary.txt), one file per run: cui `83 passed` (207 s) · guard `122 passed`
  (144 s) [83 + 122 = 205 = the floor exactly] · wiring 7 · precommit_blocklist 179 (its census copies the WORKING-TREE bytes of
  every tracked file -> the patched printguard.js IS censused now: closes RV1B/FIX1B's UNVERIFIED) · intake_manifest 12 ·
  axis_titles 35 + 3 skipped · r11_panel_contract 25 · airgap 5 · sec_hardening 9 · print_noprint 1 · static_cache 4 · ui_scale 2
  · ui_chrome_controls_browser 8 · chartframe_load_order_browser 8 · workflow_action_pins 8 · audit tst 3 + 9 xfailed ·
  installers 1 failed = test_embedded_wheel_is_in_lockstep (base.css, chartframe.js AND NOW printguard.js drifted: the wheel /
  installers are the lead's close-out, R-116 — printguard.js joins that list) · ruff clean · format 1487 · mypy 190 clean ·
  bandit rc 0 · node --check printguard.js ok · yaml parses.
- 12:05-12:28Z (d) src mutants on copies of mut/_base (= T; RV1's mk_css recipes, -k "not mutation", -x; mut/summary.txt), each
  RED BY NAME: mTopF, mBack, vYonly (reset only on a horizontal scroll; mine) -> test_a_scrolled_page_prints_from_its_top;
  mExitF -> test_a_chart_in_full_screen_leaves_it_before_the_print; mFsF -> test_a_chart_in_full_screen_prints_every_sheet_marked[bg-off];
  vZidx -> test_a_maximised_chart_prints_under_the_marking; vRbot, mR, mClone, mPx, mFix, mInset, mH -> W1[/help-Letter-0];
  mInk -> legibly[console]; mImp -> test_a_type_only_page_rule_cannot_put_the_bars_back_in_the_flow; mZ -> W10[1.75-Letter].
  Same names as RV1 / RV1B. The rest of RV1's list (V1's v* variants and triage): CARRIED, not re-run — their inputs (base.css,
  chartframe.js, the witnesses) are byte-identical to RV1's; only printguard.js and three added tests differ.
- 12:32Z mG -> cui green (55), guard test_the_guarded_sheet_at_margin_none_keeps_the_bars_off_the_notice[paged-deck-landscape]: RED by RV1's name.
  T unchanged by me (git status / diff stat as at start; printguard.js cmp = RV1B's P). No process of mine left.
## VERDICT 12:33Z: PASS. 0 PRODUCT. TEXT-1 (minor, backlog): the new IIFE's comment says the scroll clip hits "EVERY sheet" of a
scrolled page; it is page-dependent (FIX1B: /help scrolled 3000 not clipped before the carry) — scope it to "a page that is
clipped", or say the trigger is unmeasured. NOTE-1: ADR-0566 l.36 "reads nothing of the page" is stale -> ADR-0568 amendment
(R-125 already names it). NOTE-2: printguard.js joins the wheel / installers lockstep drift (close-out). NOTE-3: `-o addopts=--co`
passes the wiring guard but the job's floor fails it closed (RV1B's NOTE, still true at 205).
UNVERIFIED: a HORIZONTALLY scrolled page at None (the reset covers scrollX; the right-edge clip itself not measured); a page whose
content scrolls in an inner container (window.scrollY 0); what triggers the clip on /analysis but not /help; a desktop Chrome /
Edge; the CI runner; the wheel's own scroll with scripting off (moot: one sheet).
