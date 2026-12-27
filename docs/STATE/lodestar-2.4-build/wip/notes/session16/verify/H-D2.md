# H-D2 — designer, second pass (POLARIS R-104 hotfix). Started 01:54Z 2026-12-11.
Probes: hot/probes/H-D2/ (OWN driver drvB.py, OWN reader rdB.py, OWN server srvB.py, applier apply.py). wt/HOT untouched.
Copies: mainB (git archive a6e81648 src tests), b738B (archive /home/user/wt/b738 HEAD 40419ef2; base.css + printguard.js == main's,
cmp), protoV2 / b738V2 (= + apply.py v2), protoV3 / b738V3 (v3 = v2 + guard-state margin), protoH1 (DESIGN-H s9 verbatim).
Servers: mainB 8881 cui; protoV2 8882 cui / 8883 unc; b738B 8884 (K=3 timeline-107); b738V2 8885; protoV3 8886; b738V3 8887.
## done
- b1 (out-b1): main /help L None 23 sh, s2 only marking line y -3.2 off (RED). main /help L Minimum with Chrome's DEFAULT
  "Headers and footers" (hf=true at Save, never touched): 24 sh, bottom margin-box line ON every sheet (777.5), top y -1.0.
  v2: None 26 all marked; Minimum(hf on) 27 all; Default 37 all; Custom4 26 all; /analysis Min hf 12 all. under=0 everywhere.
  No Chrome header/footer text (no URL/title/date) on any sheet with hf on: the page's margin boxes replace it.
- b2: main /help L Minimum hf OFF (model setSetting; checkbox hidden under More settings): 23 sh = None -> the Minimum
  "route dependence" IS the hf setting. v2 Min hf off: 26 all. Guard noUAD / nojs Ctrl+P: 1 sheet bar,notice,bar.
  #738 deck guarded: b738 bars y 1.0 / 131.5; b738V2 top bar glyph box y -1.0 (edge) -> v3 adds margin 2.6vw in guard state.
  #738 lifted deck: b738 == b738V2 words+positions (3 sheets). b738V2 /help None 26 all. UNC None 26 all, no CUI text.
  Legal landscape None 29 all; /analysis A5 None 200 % 40 all (glyph box 14.3).
- crops LOOKED AT: crops/s2-main-none_v2-none_v2-minhf.png.
## in progress
- b3 (v3 dialog: guarded deck P/L, A5 Default guarded, lifted deck, guard help, nojs, A4 Min hf, jarvis+bg, daylight)
## next
- witB.py (cheap route) main vs v3; hostB.py hostile shapes on v3; print modules on protoV3 (background).
## 02:06Z
- b3 (v3): guarded deck b738V3 P/L top bar 14.7 / 18.5 ON (v2 -1.0 / -1.8); A5 Default guarded 1 sheet; lifted deck 3 sh;
  guard help + nojs 1 sheet (bars 57.5 / 190.2); /help None 26 all; A4 Min hf 25 all; daylight 26 all; jarvis+bg: driver 'no pdf' (re-run in b4).
- witB.py (headless shell, injected @page margin 0, page.pdf margin 0): main /help 23 sh == dialog main None (marking lines per
  sheet equal, words 23/23); v3 26 == dialog v3 None (26/26) and == dialog v2 None. Plain page.pdf main: 21 marked (not faithful).
- hostB.py on v3 (lifted, margin 0): holds unfix-type(0,0,2)!important; FALLS unfix-class-later(0,1,1) 1..26, unfix-2class 2..26,
  hide-children 1..26, visibility 1..26. Census main/#738: only the deck's body.op-paged>:not(.op-print-pages) touches the bars.
- H-A1's census (44 pages) + mx (17: Legal/A4/A5/Letter x 4 margins) PDFs on DESIGN-H proto, read by MY reader: 0 faults.
- print modules on protoV3: marking 30 passed; guard 4 failed 109 passed — 3x test_mutation_the_force_without_its_id_goes_red_by_name
  ("the id is not where expected": my guard rule carried :not(#sf-print-guard)) + 1 cascade (/help-type-only-Letter goto timeout).
  -> v4 = the guard-state rule WITHOUT the id. Guard module on protoV4 running.
## 02:12Z — DONE (design written: hot/DESIGN-H-v2.md)
- v4 (rule G without the id): guard module 113 passed (153.64s), marking module 30 passed (107.43s) on protoV4.
- guardsim.py (cheap route, guarded, body.op-paged, margin 0): v2 top -1.0 off; v4 14.7 on (= dialog).
- b4 dialog: v4 guarded deck P 14.7/147.5, L 18.5/140.0, under 0; DESIGN-H form (b738H1) guarded deck L: 14 notice words under the
  top bar (crop LOOKED AT crops/guarddeck-L-h1-vs-v4.png); v4 lifted deck None/Default == b738 (lines 1.0/481.7; 40.7/477.2);
  v4 /help None 26 all; Min hf off 26 all; guard + nojs 1 sheet 57.5/190.2. jarvis+bg: driver 'no pdf' twice (NOT RE-RUN).
- NOTE: from b2 on, drvB sets hf FALSE when a run omits hf (patched $box); b1's v-help-L-Min is the untouched-default run (hf true).
- servers stopped; wt/HOT git status empty.
UNVERIFIED: printer; other browsers / Chromium <158; W8 twin (rule G removed) cheap route; W9 twin; real git merge with #738;
LODESTAR under it (H-A1 testimony); jarvis+bg in the dialog.
