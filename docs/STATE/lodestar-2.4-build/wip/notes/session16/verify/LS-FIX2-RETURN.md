# LS-FIX2 RETURN — lane S fixer after verifier 2 (wt/LS @ 1bd831ae), WHOLE step incl. R-113. STATUS: DONE. REBUILD NEEDED. lead_ruling_needed: none.

FIRST PASS (01:16-01:55Z, carried; re-confirmed by the 03:20Z gate): LS-V2-F1 + R-103 and R-105 item 8 at ONE site
(`session_payload.restore_payload`: only `unclassified` exactly is Unclassified; absent/padded/other = CUI, said; a file never
lowers — KEPT_CUI); Nd refused (MARKING_REFUSED); G1 fail closed; E1 fixed words; T1-T8 killed by name; X1/X2 words.

R-113 (successor, 02:33-03:25Z):
- (1) RED SEEN: interop "4 failed, 17 passed" (the four [timeline] cases). MOVED BY NAME via `_restored`: the receiving session is
  made Unclassified first (old line kept in a comment, R-105/R-113). `_SET_BY` and the attribute census untouched. GREEN 21.
  Teeth kept: Compare now RAISES the marking, so "restore ignores the record's marking" (MA) and "rule blocks a raise" (MB) are
  red BY NAME in this file (MA: 6 with the intake linked); "rule removed" (MC) green here by design, 32 red in marking_doors.
- (2) Nd's refusal SAID on the no-script form route: `perform` -> `_warn(st, page, MARKING_REFUSED)`; server `/marking` passes the
  landed page. New tests (fail_closed): RED 20 failed -> GREEN 86. Mutants N3 (sentence dropped) 20, N4 (no landed page) 10,
  N5 (said as a pass) 20 red by name. Archive probe 3.10 == 3.13: 12/12.
- GATE: 89 files one per run — 86 green; pyz lockstep pair (REBUILD NEEDED); pdfdetach x2 (env-only); schedule_page_browser 1
  (passed ALONE: load). ruff, format (2278), mypy (195), bandit rc 0.
- PINS MOVED: first pass's six (notes) + the four interop [timeline] cases.
UNVERIFIED: Windows, macOS, 3.11/3.12, non-Chromium browsers. Detail: notes/LS-FIX2.md ("R-113").
