# CUI-fix-v1 RETURN — FIXED (W = build/wt/cui; nothing staged/committed)
Files changed by me: docs/adr/0565-*.md, docs/STATE/HANDOFF.md, docs/STATE/NEXT-SESSION-PROMPT.md,
tests/web/test_cui_marking_every_sheet_browser.py. (base.css/SESSION-LOG diffs are the lead's/earlier, not mine.)
Trap hit: PYTHONPATH must be exported in EVERY bash call, else tests import /home/user's src (wrong base.css).
## Proof, per defect
1 ADR Verification stale: red = `grep "21 tests\|21 failed"` hit; scratch copy (src+tests copied, base.css = c04193ae's)
  run: 25 failed, 1 error (every id, each by name; the 1 error = scanline twin teardown). W: 25 passed (77 s). Text now 25 / 25 failed + 1 error.
2 ADR structure: Decision item 4 added (scanline rule, witness test_a_jarvis_print_shows_its_content_on_every_sheet,
  twins ..scanline_blanks.. and ..scanline_rule_on_screen..); jarvis bullet removed from NOT done; NOT-done header now names the HUD
  and installer guard as separate tasks (rulings 4, 5).
3 HANDOFF: ADR-0564 = #755 on main @231cc3bf; 25 tests; 25 passed / 25 failed + 1 error; jarvis moved into What landed; NOT-fixed header
  = separate tasks.
4 NEXT-SESSION-PROMPT: jarvis dropped from "Next"; HUD + installer guard marked separate tasks.
7 Ruling 7: red first — W under fonts-ci3.conf: 3 twins fail `22 == 21` (and the scanline twin has the same typed 21). Fix (test only):
  `_ALL` -> `_all_unmarked(n)`; the paper-check twin takes `expected` as a function of the full fault list; n = len(sheets) from the PDF,
  lower bound n >= PAGES["/help"] (10); scanline twin derives "sheet i of n". Other typed counts audited: PAGES / at_least lower bounds
  (10, 3), `> 500` screen snapshot (DOM, not fonts), `len(texts)==2`, `len(v)==3` — none font-dependent. Docstring "21 sheets" -> "21 or 22".
  Green: 4 twins 4 passed under CI fonts (22 sheets); FULL module 25 passed default fonts AND 25 passed under fonts-ci3.conf.
  Teeth: scratch copy with `every[2:]` -> `every[3:]` goes red on [first-sheet-only] alone (the derived expectation can still fail).
8 Ruling 8: ADR Consequences now has "LIMIT — supported print path is Chromium (Edge, Chrome); Firefox/Safari print in-flow bars on first
  and last sheet only; no detection/warning; not run there (UNVERIFIED as a print)"; HANDOFF NOT-fixed has the same in one bullet;
  NEXT-SESSION-PROMPT carries one clause.
## Gates run on W
ruff check + format --check on the test file: clean. test_state_docs + test_standing_rules: 12 passed. audit doc/tst/cui: 4 passed, 29 xfailed.
Not run: full suite, mypy, bandit (no src change); the wheel/installers are untouched (docs + test only — lead to confirm no rebuild owed).
## Left alone (beyond the 6 defects -> lead decides)
docs/STATE/SESSION-LOG.md lines ~21316-21329 still say "ADR-0564 is held by the G6 Pe work", "(21 tests)", "21 passed; 21 failed + 1 error".
ADR text "the strict CSP does not forbid inline styles" (ADR-0565 'second copy' para) reads against CLAUDE.md's strict-CSP claim — unchecked.
