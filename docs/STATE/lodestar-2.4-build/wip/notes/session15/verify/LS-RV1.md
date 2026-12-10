# LS-RV1 notes — re-verifier after fixer 1, lane S (lead A181) — T = wt/LS @ 1bd831ae
- Read: _COMMON whole, STAGE-RULES whole, rulings R-82/R-89/R-93/R-94/R-96/R-98 (lane S's), lanes/LS.md whole (R-93/94/98 amendments),
  LS-FIX1-RETURN + LS-FIX1.md, LS-V1.json, LS-B-RETURN.
- Launch text says "finish or redo ONLY ITEM 7" AND "you edit no tracked file": item 7 was FINISHED (LS-B-RETURN, R-96 confirmed,
  V1 HOLDS) -> I VERIFY item 7 (R-94 checks), edit nothing.
- Scratch: scratch/LS-RV1/
- Import trap: PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py, 3.13.18 (printed).
- (a) FIX DIFF: V1's mut/tree = the PRE-FIX state (tools/restore test copies byte-equal to LS-FIX1's before-copies) ->
  scratch/LS-RV1/fix-src.diff, fix-tests.diff. src: __main__.open_browser win32 -> os.startfile itself (R-98 N1);
  server.py docstrings only (X1); session_payload `if "marking" in rec:` (F1, R-98); census pin += os.startfile (by name, R-98).
  tests: tools 13->19 (fixture plants rel/, +relative-named-first PATH, +T2, +T3, win32 case MOVED to startfile tests per R-98,
  darwin kept with the same asserts); restore: +kind assert (T4). No assert deleted or loosened except the win32 param that R-98's
  behaviour change obsoletes (replaced by stricter asserts: started==[URL], webbrowser never asked).
  Writer check for F1: build_payload writes "unclassified"/"cui" lowercase (session_payload.py line ~373) -> legit round trip unchanged.
- ITEMS 1-7 + touched files, one run each (scratch/LS-RV1/run-lane.txt): txlog 63, card 1, dates 35 (no skip: python3.10 on PATH),
  doors 18, marking 16, restore 11, tools 19 — all passed.
- IN PROGRESS: run-gate.txt (38 files = fixer's 33 + 5 restore-route/java-on-path files). NEXT: mutants (scratch/LS-RV1/mut.py: V1's 34
  verbatim, B10/V18/B14 anchors re-expressed, + R1-R9 on the fix) -> archive in a copy -> p7/p4/fuzz on 3.10+3.13 -> statics.
