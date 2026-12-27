# P-V1 — lane P BUILD round, STEP 2: the FIRST VERIFIER, session 18, lead A184
Agent: P-V1, Opus 5.5 (EVERY agent of session 18 is Opus 5.5; Fable spent until 2026-12-17 05:00Z): ADR-0564's Fable
first verifier is NOT met on this step. Started 2026-12-12T17:21:17Z. T = $B/wt/PB (detached ba09ff5). Scratch $B/scratch/P-V1/.
No predecessor notes existed (fresh start).
Read whole: _COMMON-S18/S17/S16, STAGE-RULES, LEAD-RULINGS A181/A182/A183/A184, lanes/P-BUILD.md, DESIGN-P-v3, P-B.md, P-B-RETURN.md.

## (1) the diff, read WHOLE (17:24:58Z)
- 14 tracked files modified + 2 new test files; ONLY the brief's owned files (git status). src = P-v3.patch byte for byte except
  comments (shell _HEAD comment, css comments) and the README Q-g sentence (compared: patch applied to a git-archive copy of ba09ff5,
  diff -u of each file; scratch/P-V1/patchcmp). printguard.js NOT touched. No pyz change.
- Import trap: PYTHONPATH=T/src -> .../wt/PB/src/schedule_forensics/__init__.py.
## (2) witnesses red on ba09ff5 (git-archive copy scratch/P-V1/base + the two new modules copied in)
- print_sheets: "11 failed, 7 passed in 42.77s" — W1 k3/twin, W2 x6 red by fault ("A5 100 %: prints … sheets"); W4 x2 + m7in red
  by ANCHOR (they are guards of the new rule, not witnesses of the defect); W3, W5 x4, mInk/mInkZone twins green (regression, as designed).
- print_guard: "41 failed in 24.61s" — W6 "the sheet reads…/prints 3 sheets", W8 "Chromium did not lift the guard" x6, W9, W10
  AttributeError, W11 404, W12 [4297,4297,1] [4444,4444,1] [2197,2197,1] [11211,11211,1] title [0,19]->[0,19]; twins red on anchors.
- GREEN on T (17:29:57Z re-read): print_sheets "18 passed in 41.77s"; print_guard "41 passed in 25.52s" (logs scratch/P-V1/W-T-*.log).
## (4) built archive + harness
- Archive built in a COPY (scratch/P-V1/arch = T without .git): "wrote lodestar/LODESTAR.pyz (1,961,329 bytes, 60 members)",
  sha256 7c0521fc…; member printguard.js sha256 bb0f76e81a87e9f3 = the src file's. Served under python3.10 -I (--no-browser
  --no-shortcut, fresh HOME, PATH=/usr/local/bin:/usr/bin:/bin): /static/printguard.js 200 (4003 B), /launch and /onepager each
  one ls-print-guard, printguard.js before lodestar_view.js; converter named = arch/tools/mpxj db634566.
- Harness RED proven first (P-A2's run_red.py, headed CfT 158 under Xvfb, R-98 flags): scroll 0 None 13 sheets sheets_no_bottom [];
  scroll 1400 None 13 sheets bottom_text [0 x13] sheets_no_bottom [1..13]; Default 14 sheets the same (log scratch/P-V1/red.log).
- Driver: scratch/P-V1/dlg/run_arch.py = P-F2's run_ls3.py with Ls -> archls.ArchLs (one python3.10 -I archive per run; states
  through the page's own doors: example button, k3 = dx._book(dx._rows()) uploaded via #lsFile, the twin via #lsFile + fields form);
  nojs runs load the state in a scripted page first (the server keeps it). Batteries scratch/P-V1/dlg/build.json (47) / base.json (14).
## statics on T
- ruff check "All checks passed!"; ruff format --check "2470 files already formatted"; node --check lodestar_studio.js OK;
  mypy src/ "Success: no issues found in 195 source files"; bandit -q -r src exit 0.
## CI Java (the twin W1 witness on the browser job) — SIMULATED
- ci.yml: the browser job runs tools/browser_modules.py's census (both new modules are in it; a skip fails the job) but has NO
  "sudo chmod -R go-w /usr/lib/jvm" step — the test job (:59-63) and installer-smoke (:507) have it, with the comment "this image
  ships its JDKs world-writable (measured on #741)". No browser module before this one runs the real converter (grep).
- Simulation (scratch/P-V1/simroot: a copy of java-21 renamed temurin-21-jdk-amd64, chmod -R go+w; JAVA_HOME + PATH at it; the
  bridge's _POSIX_ROOT re-pointed at simroot): capability() -> available False, "Java was found at …temurin-21…/bin/java, but … can
  be changed by another user of this computer, so it was not run". Control (real /usr/lib/jvm): available True.
## (4) the headed battery D1-D3, D7, D8 on the BUILT archive (python3.10 -I) — 17:38:15Z
47 runs (scratch/P-V1/build-battery.log; PDFs out-build/), 0 "Print preview failed.", 0 errors, no timeout.
- D7 (R-168): REAL Ctrl+A (4403 / 4523 chars selected) + REAL Ctrl+P + "Selection only" asked: ticket selectionOnly FALSE (not
  offered) on example K=1 and k3 K=3, Letter Default and None -> example 1 sheet mk [2] src [1] 169/161 words (the slide);
  k3 3 sheets mk [2,2,2] src [1,1,1] ~300 words each; selection after the print 0.
- D8: scripted #lsTitle select (12): not offered, 1 sheet mk 2 — BUT the box's selection is still there after (after.sel 12);
  scripted triple-click .ls-fine (333): not offered, 1 sheet mk 2, after 0; scripting OFF Ctrl+A example / k3: OFFERED (TRUE) ->
  the guard sheet mk 2 + notice; scripting OFF triple-click .ls-fine: OFFERED -> 1 sheet mk 0 strips 0, 8 words (BLANK UNMARKED);
  scripting OFF click + Ctrl+A in #lsTitle: OFFERED -> 1 sheet mk 0, 8 words (BLANK UNMARKED) = the disclosed limit, NOT marked.
- D1 (P-w11): k3 A5 None/Minimum, Letter 130 None, A4 110 Default, Legal None, Letter 106 Default, A4 103 None, the button
  opener A5 None: 3 sheets mk [2,2,2] src [1,1,1] each; the twin (mpp, Java, converter db634566) same 7 cases: 2 sheets mk [2,2].
- D2 (P-guard): non-Chromium k3/example/compare/empty/launch at None and Default: 1 sheet, mk 2, notice 1, src 0 (text = marking,
  notice, marking only); lifted empty onepager / launch / compare: 1 sheet mk 2, "Nothing on this page prints" 1; scripting off
  k3 / launch: guard sheet mk 2 notice 1; non-Chromium flip: umk 2 mk 0 (the NEW marking); lifted flip A5 None: umk [2,2,2].
- D3 (N1 subset): example / k3 / twin with .ls-main scrolled to the bottom, None / Minimum, short viewport: K sheets, all marked.
- Tally: every sheet of every run carries its marking whole (mk+umk = 2, cut 0) except EXACTLY the two scripting-off partial rows.
  K == sheets on every lifted run. The reader's "edge" flag fires on 25 runs, all at Margins None: the strips print to the
  paper's edge by design (no margin chosen; text whole on the sheet) — NOTE, a physical printer's unprintable edge is P11 UNVERIFIED.
- NOTE: during the battery the agent proxy logged 20 refused connections to www.google.com:443. The archive server ran with env
  HOME/PATH/LANG only (no proxy variables), so it could not have reached the agent proxy; the headed Chrome for Testing was
  launched with the full environment — R-98 measured that class as the full browser's. Not strace-measured this run (UNVERIFIED).
## D7 / D8 / red rows on ba09ff5 (scratch/P-V1/base, in-process from base/src; scratch/P-V1/base-battery.log) — 17:41:03Z
- D7 T: Ctrl+A (4297 / 4408) + Ctrl+P: selectionOnly TRUE (offered) -> example 1 sheet mk 2 src 1, 90 words (strips + source only,
  no slide); k3 3 sheets mk [2,2,2], 90 words each — R-168's reading re-measured (marked, content-free).
- D8 T: scripted title select / scripted triple-click / scripting-off triple-click / scripting-off title: OFFERED -> 1 sheet mk 0,
  8 words (BLANK UNMARKED) each. So the build closes the two scripted rows; the two scripting-off partial rows stay (disclosed).
- Reader red in LODESTAR context: T launch Default 1 sheet mk 0; empty None 0 words; k3 A5 None 7 sheets mk [1,0,1,0,1,0,1];
  the twin A5 None and Letter 130 None 5 sheets mk [1,0,1,0,1]; non-Chromium k3 3 sheets no notice.
## (5) the 13 moved pins, read one by one (anti-weakening) — 17:43:48Z
1 deck_studio NEW_FINE: the studio's new sentence, old text in a comment — moved for its reason (R-97), equality kept.
2 launch ::compliance_chrome: count(marking) 2 -> 4 twice; the two re.findall asserts on the FRAME's bars unmoved (still exactly
  ("cui","top"),("cui","bottom")) — the frame cannot lose a bar under the 4. OK.
3 launch _LAUNCH_ASSETS += printguard.js; asserted as set EQUALITY (exact), "none of Polaris² v1 files" assert kept. OK.
4-7 server _STUDIO_SCRIPTS: printguard FIRST; asserted as ordered list EQUALITY. OK. (+ _STATIC_PROBES printguard 200: new.)
8 pyz MEMBERS += printguard.js; 59 -> 60; test renamed (old name in a comment; no other reference to either name in the tree).
8b exact list: shared == ["schedule_forensics/web/static/printguard.js"] — tighter than a predicate. OK.
9 crlf test: no edit. 10-11 deck_browser H_CENSUS 594->599, 878->883 (= +5, the guard's five elements); ids/sha/svg unchanged. OK.
12 progress_page: the A6 escape REMOVED (always == k): TIGHTENED; docstring + CUTS comment made true. OK.
13 page_hygiene docstring only. OK. No other existing assert changed (git diff HEAD -- tests read whole). VERDICT: none loosened.
- pyz on the archive rebuilt in my copy (scratch/P-V1/arch, .githooks present): "36 passed in 13.65s"; py310 module with
  LODESTAR_PYTHON310 on that archive: "11 passed in 11.82s".
## (3) mutants — each in a COPY (scratch/P-V1/mut/c/<name>: T's src/tests/tools/lodestar/pyproject, intake symlinked; made by
mut/make.py from mut/mutants.py; run: both new modules, -rA; results mut/res-<name>.log; mut/an.py splits behavioural reds from
the in-file twins' "anchor moved" reds) — 18:00:26Z, in progress:
m7in: 11 failed, 48 passed in 65.51s (0:01:05) | behavioural red 8 | anchor-only red 3
mInk: 11 failed, 48 passed in 64.00s (0:01:03) | behavioural red 10 | anchor-only red 1
mInkZone: 4 failed, 55 passed in 61.66s (0:01:01) | behavioural red 3 | anchor-only red 1
mPG: 22 failed, 37 passed in 42.82s | behavioural red 22 | anchor-only red 0
mHide: 14 failed, 45 passed in 59.76s | behavioural red 9 | anchor-only red 5
mVis: 22 failed, 37 passed in 62.26s (0:01:02) | behavioural red 22 | anchor-only red 0
mEmpty: 10 failed, 49 passed in 61.65s (0:01:01) | behavioural red 10 | anchor-only red 0
mMark: 1 failed, 58 passed in 60.99s (0:01:00) | behavioural red 1 | anchor-only red 0
mGuardInk: 32 failed, 27 passed in 60.48s (0:01:00) | behavioural red 32 | anchor-only red 0
mSel: 5 failed, 54 passed in 61.24s (0:01:01) | behavioural red 4 | anchor-only red 1
mSelAsync: 5 failed, 54 passed in 61.47s (0:01:01) | behavioural red 4 | anchor-only red 1
mIdHide: 4 failed, 55 passed in 59.08s | behavioural red 1 | anchor-only red 3
mLayerHide: 6 failed, 53 passed in 59.35s | behavioural red 3 | anchor-only red 3
mPlainHide: 2 failed, 57 passed in 61.26s (0:01:01) | behavioural red 0 | anchor-only red 2
vPos: 59 passed in 61.89s (0:01:01) | behavioural red 0 | anchor-only red 0
vSelfVis: 59 passed in 62.05s (0:01:02) | behavioural red 0 | anchor-only red 0
vForcePlain: 59 passed in 60.50s (0:01:00) | behavioural red 0 | anchor-only red 0
vForceId: 59 passed in 61.04s (0:01:01) | behavioural red 0 | anchor-only red 0
vForceLayer: 3 failed, 56 passed in 57.37s | behavioural red 0 | anchor-only red 3
vScreen: RUNNING | behavioural red 0 | anchor-only red 0
- vForcePlain / vForceId / vForceLayer = the guard's three FORCE copies (R-70's class: a page print rule that HIDES the guard)
  each removed alone: NO behavioural red. POLARIS holds R-70 with test_a_page_print_rule_cannot_hide_the_bars_or_the_notice +
  force twins; lane P's module holds only R-71 (FORCE_SHOW). v3 §3.3 says "held three ways … as R-70 / R-71 hold POLARIS's".
  Behaviour under a hostile hide: to be measured (scratch/P-V1/hostilehide.py) after the campaign.
## (3) mutant campaign COMPLETE — 18:18:15Z (mut/res-*.log; 'behavioural red' excludes the in-file twins' anchor reds)
m7in: 11 failed, 48 passed in 65.51s (0:01:05) | behavioural red 8 | anchor-only red 3
mInk: 11 failed, 48 passed in 64.00s (0:01:03) | behavioural red 10 | anchor-only red 1
mInkZone: 4 failed, 55 passed in 61.66s (0:01:01) | behavioural red 3 | anchor-only red 1
mPG: 22 failed, 37 passed in 42.82s | behavioural red 22 | anchor-only red 0
mHide: 14 failed, 45 passed in 59.76s | behavioural red 9 | anchor-only red 5
mVis: 22 failed, 37 passed in 62.26s (0:01:02) | behavioural red 22 | anchor-only red 0
mEmpty: 10 failed, 49 passed in 61.65s (0:01:01) | behavioural red 10 | anchor-only red 0
mMark: 1 failed, 58 passed in 60.99s (0:01:00) | behavioural red 1 | anchor-only red 0
mGuardInk: 32 failed, 27 passed in 60.48s (0:01:00) | behavioural red 32 | anchor-only red 0
mSel: 5 failed, 54 passed in 61.24s (0:01:01) | behavioural red 4 | anchor-only red 1
mSelAsync: 5 failed, 54 passed in 61.47s (0:01:01) | behavioural red 4 | anchor-only red 1
mIdHide: 4 failed, 55 passed in 59.08s | behavioural red 1 | anchor-only red 3
mLayerHide: 6 failed, 53 passed in 59.35s | behavioural red 3 | anchor-only red 3
mPlainHide: 2 failed, 57 passed in 61.26s (0:01:01) | behavioural red 0 | anchor-only red 2
vPos: 59 passed in 61.89s (0:01:01) | behavioural red 0 | anchor-only red 0
vSelfVis: 59 passed in 62.05s (0:01:02) | behavioural red 0 | anchor-only red 0
vForcePlain: 59 passed in 60.50s (0:01:00) | behavioural red 0 | anchor-only red 0
vForceId: 59 passed in 61.04s (0:01:01) | behavioural red 0 | anchor-only red 0
vForceLayer: 3 failed, 56 passed in 57.37s | behavioural red 0 | anchor-only red 3
vScreen: 14 failed, 45 passed in 61.88s (0:01:01) | behavioural red 14 | anchor-only red 0
vEmptyShown: 18 failed, 41 passed in 62.99s (0:01:02) | behavioural red 18 | anchor-only red 0
vRootKept: 59 passed in 62.35s (0:01:02) | behavioural red 0 | anchor-only red 0
vNoHasZone: 2 failed, 57 passed in 57.94s | behavioural red 2 | anchor-only red 0
vNoPaged: 59 passed in 62.29s (0:01:02) | behavioural red 0 | anchor-only red 0
vNothingVis: 10 failed, 49 passed in 63.29s (0:01:03) | behavioural red 10 | anchor-only red 0
vNothingSentence: 10 failed, 49 passed in 63.09s (0:01:03) | behavioural red 10 | anchor-only red 0
vNothingNotice: 6 failed, 53 passed in 64.99s (0:01:04) | behavioural red 6 | anchor-only red 0
vLaunchNoScript: 3 failed, 56 passed in 62.69s (0:01:02) | behavioural red 3 | anchor-only red 0
vHeadNoScript: 23 failed, 36 passed in 42.69s | behavioural red 23 | anchor-only red 0
vFrameAlwaysCui: 59 passed in 63.43s (0:01:03) | behavioural red 0 | anchor-only red 0
vFrameAlwaysUnc: 1 failed, 58 passed in 62.71s (0:01:02) | behavioural red 1 | anchor-only red 0
vLaunchAlwaysCui: 2 failed, 57 passed in 61.11s (0:01:01) | behavioural red 2 | anchor-only red 0
vLaunchAlwaysUnc: 3 failed, 56 passed in 60.84s (0:01:00) | behavioural red 3 | anchor-only red 0
vNoGuardFrame: 27 failed, 32 passed in 60.65s (0:01:00) | behavioural red 27 | anchor-only red 0
vNoGuardLaunch: 5 failed, 54 passed in 60.68s (0:01:00) | behavioural red 5 | anchor-only red 0
vNotServed: 28 failed, 31 passed in 43.15s | behavioural red 27 | anchor-only red 1
vScriptLast: 23 failed, 36 passed in 42.12s | behavioural red 23 | anchor-only red 0
## survivors examined — 18:19:29Z
- vForceLayer / vForceId / vForcePlain (R-70's class: the guard's FORCE copies) — probe scratch/P-V1/hostilehide.py (POLARIS's
  four HOSTILE hide shapes from test_print_guard_non_chromium_browser.py, a guarded non-Chromium deck, the module's guard_faults):
  T: all four shapes [] (held). T without @layer: out-ranks-the-guard -> "the sheet reads ''", 0 strips (the expected no-@layer
  limit, POLARIS names the same). vForceLayer (WITH @layer): out-ranks-the-guard -> "the sheet reads ''", '0 strips read the
  marking' = a BLANK UNMARKED guard sheet. vForceId (no @layer): classes-out-rank-the-force -> blank unmarked (T no-@layer: []).
  vForcePlain (no @layer) = T no-@layer: equivalent (the id copy covers it, like mPlainHide). => TEETH-1: two of the three force
  copies change behaviour under R-70's hostile class and survive all 59 tests; lane P has no R-70 witness (POLARIS has 4 + twins).
- vFrameAlwaysCui (frame passes print_guard(False)): probe scratch/P-V1/nojsunc.py, an UNCLASSIFIED session, scripting off:
  T deck/launch guard sheet reads Unclassified twice []; the mutant's DECK sheet reads "CONTROLLED UNCLASSIFIED INFORMATION • CUI"
  (over-marking) — survives (W7 runs CUI only; W6/flip run scripted, where render() repaints). => TEETH-2 (the safe direction).
- vPos (position:static! dropped), vSelfVis (the guard's own visibility force dropped): equivalent on the shipped CSS — no LODESTAR
  print rule positions a body child but .ls-root; the guard div has no box of its own to paint. NOTE.
- vRootKept (the nothing rule's .ls-root{display:none} dropped): equivalent — in print .ls-root is position:fixed and every
  descendant visibility:hidden, so it adds no sheet and no ink (W8 exact text still passes). NOTE.
- vNoPaged (':not(.ls-paged)' dropped): equivalent on real pages — re-measured (scratch/P-V1/scrollcheck.py): k3 and the pair carry
  a .ls-print-zone (1), so ':not(:has(.ls-print-zone))' already excludes every deck. NOTE.
- N1 re-measured on T: window.scrollTo(0,1400) -> [0,0] on example / k3 / pair / launch / empty, screen and print media: the
  served printguard's scroll block is a no-op (removing it is equivalent) — Q-a holds.
- mPlainHide: equivalent (only its anchors red), as the builder showed. vScriptLast: my anchor removed the head script outright =
  a duplicate of vHeadNoScript (23 red); a REORDER mutant was not run (P-A2's listener-order reading carried).
## CI-1 — the twin W1 witness on CI's browser job, SIMULATED (18:23:10Z)
- T's W1 twin test run with the runner-shaped JDK (env -i, JAVA_HOME + PATH at simroot's world-writable copy, -p simroot_plugin
  re-pointing the bridge's POSIX scan): "E playwright…TimeoutError: Page.wait_for_function: Timeout 180000ms exceeded." —
  "1 failed in 181.37s" (scratch/P-V1/ci-sim-twin.log). Not a skip: a FAILURE of the browser job, unless the image's JDKs are no
  longer world-writable (the premise is ci.yml's own comment, measured on #741 — not re-measured on a runner: UNVERIFIED) or the
  browser job gets the test job's "sudo chmod -R go-w /usr/lib/jvm" step (ci.yml is not lane P's file: the lead's ruling).
## (6) THE GATE on T, one file per run (scratch/P-V1/gate/*.log; finished 18:42:23Z)
- test_axis_titles: 35 passed, 3 skipped in 0.24s
- test_bar_drill: 6 passed in 1.18s
- test_browser_resolver: 5 passed in 0.15s
- test_intake_manifest: 12 passed in 4.50s
- test_lodestar_deck_browser: 13 passed in 21.41s
- test_lodestar_deck_studio: 13 passed in 70.08s (0:01:10)
- test_lodestar_frame_browser: 49 passed in 9.54s
- test_lodestar_lane_s_doors: 18 passed in 2.26s
- test_lodestar_launch: 5 passed in 0.70s
- test_lodestar_launch_browser: 14 passed in 4.41s
- test_lodestar_page_hygiene: 13 passed in 1.08s
- test_lodestar_page_space_browser: 76 passed in 233.04s (0:03:53)
- test_lodestar_progress_page: 83 passed in 113.48s (0:01:53)
- test_lodestar_pyz: 4 failed, 32 passed in 13.10s
- test_lodestar_schedule_page_browser: 162 passed in 185.18s (0:03:05)
- test_lodestar_schedule_words: 109 passed in 24.30s
- test_lodestar_server: 197 passed in 32.21s
- test_lodestar_studio_api: 27 passed in 2.83s
- test_lodestar_studio_browser: 80 passed in 65.83s (0:01:05)
- test_lodestar_studio_schedule_controls: 51 passed in 5.66s
- test_lodestar_surface_uid: 26 passed in 2.04s
- test_monolith_split_contract: 88 passed in 0.95s
- test_onepager_deck_browser: 63 passed in 125.19s (0:02:05)
- test_onepager_deck_render: 18 passed in 129.40s (0:02:09)
- test_onepager_summary_fit: 5 passed in 0.43s
- test_precommit_blocklist: 179 passed in 48.35s
- test_presentation_fixes: 5 passed in 0.88s
- test_print_marking_ci_wiring: 10 passed in 1.07s
  (test_onepager_deck_render: reports/ "10 passed in 16.86s", then web/ "18 passed in 129.40s" — one log name, both read.)
- pyz on T: the 4 LOCKSTEP reds = REBUILD NEEDED (committed_pyz_byte_identical, members_exactly_the_allowlist, exactly_60_members,
  static_members_are_exactly_what_the_server_serves); on the copy with the archive rebuilt: 36 passed; py310 there: 11 passed.
- axis_titles 3 skipped = as on T before (builder's note). Statics: ruff / format / mypy / bandit / node clean (above).
- NOT RUN (named): tests/reports/test_pptx_libreoffice_interop.py (names lodestar_shell only; LibreOffice), and POLARIS's
  web/test_cui_marking_every_sheet_browser.py + web/test_print_guard_non_chromium_browser.py (they name printguard.js, which
  lane P does not change; byte-identical to ba09ff5's — git status).
## (7) the sentences, against what the build does
- README Print sentence: "each slide on a sheet of its own, between its two marking strips, on any paper and at any scale" —
  TRUE in the measured matrix (D1, W1); "another browser — or scripting off — prints ONE sheet with the marking and a note" —
  TRUE (D2, W6/W7); "Printing clears any text you have selected on the page, so the print box does not offer Selection only" —
  the box is not offered in every scripted row (D7/D8), BUT a slide-title box's selection is STILL SELECTED after the print
  (build D8 in-example-title: after.sel 12) => TEXT-1. Q-g sentence: TRUE (D8 scripting-off rows blank unmarked). Limits: TRUE as
  measured (v3 §4 carried; A6 200 % long Compare source not re-run by me).
- Studio _export_section sentence and the palette label: TRUE (D1/D2: Edge/Chrome = K sheets; another browser = one page).
- lodestar_launch.py module docstring: "…so LODESTAR 2.0 loads nothing of Polaris²'s here" — FALSE now (/launch loads
  /static/printguard.js) and it ships in the archive => TEXT-2. Test text made false: test_lodestar_server.py :463 comment
  "LODESTAR 2.0 loads its OWN files and none of Polaris²'s"; test_lodestar_launch.py module docstring :11 "loads NONE of
  Polaris²'s files" => TEXT-3 (tests only).
## FINDINGS (2026-12-12T18:42:36Z) — PRODUCT 0 · TEETH 2 · CI 1 · TEXT 3 · NOTES
- TEETH-1 (LAW 1 guard, R-70's class): the guard's FORCE copies have no witness. vForceLayer and vForceId each pass all 59 tests;
  under POLARIS's hostile hide shapes (hostilehide.py) vForceLayer + "out-ranks-the-guard" and vForceId (no @layer) +
  "classes-out-rank-the-force" print the guard sheet BLANK and UNMARKED ("the sheet reads ''", 0 strips), where T prints it
  marked. v3 §3.3 claims the force is held three ways "as R-70 / R-71 hold POLARIS's"; only R-71 (FORCE_SHOW) is tested.
  Remedy (tests only): R-70's hostile-hide witnesses + force twins, as tests/web/test_print_guard_non_chromium_browser.py has.
- TEETH-2 (marking guard, the safe direction): vFrameAlwaysCui (frame renders print_guard(False)) passes all 59; an UNCLASSIFIED
  session with scripting off then prints the guard sheet marked CUI (nojsunc.py). W7 runs CUI only. Remedy: W7 Unclassified case.
- CI-1 (CI wiring, outside lane P's files): the browser job lacks the test job's JDK chmod step; under a runner-shaped
  world-writable JDK the twin W1 witness FAILS after 180 s (simulated, ci-sim-twin.log) — Q-f's "a skip is a finding" becomes a
  red browser job. Premise "the image's JDKs are world-writable" = ci.yml's comment (#741), UNVERIFIED on a runner now.
- TEXT-1 README: "Printing clears any text you have selected on the page" — a slide-title box's selection survives the print
  (build D8: after.sel 12; the box is still not offered). TEXT-2 lodestar_launch.py docstring "loads nothing of Polaris²'s here"
  (ships). TEXT-3 the two test texts (server :463 comment; launch module docstring :11).
- NOTES: (a) at Margins None the strips print to the paper's edge (25 runs; text whole) — a physical printer UNVERIFIED (P11);
  (b) 20 refused www.google.com:443 during the headed battery, attributed to the headed CfT (the archive ran with no proxy env),
  not strace-measured; (c) equivalents: mPlainHide, vPos, vSelfVis, vRootKept, vNoPaged, printguard's scroll block (N1 re-measured);
  (d) the builder's W2 deviation (Compare deck = _cap_pair, the long-name pair held by pin 12) accepted — the long-name pair at
  A6 150 / A5 200 / Statement 200 / Letter 130 has no K-sheet witness of its own beyond pin 12's papers (NOTE, not re-measured);
  (e) VERSION still says 2.4.0 (R-80 (iii), stage F); (f) ADR-0564's Fable first verifier NOT met (Opus 5.5).
## UNVERIFIED
Chrome / Edge stable, Firefox, Safari; a physical printer; CI's real runner (Java perms; CfT 160 for the new modules); the
A6 200 % long-Compare-source limit (carried from v3, not re-run); Windows fonts; a pointer click in the dialog.
