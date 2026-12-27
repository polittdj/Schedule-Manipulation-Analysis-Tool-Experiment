# WP5 RETURN — the ADRs for PR #738, final (session 20, lead A186), 2026-12-18

Tree: /tmp/claude-0/s/633146967856/scratchpad/build/wt/WP5 (detached at 419c1e0). Only `docs/adr/**` touched; no src,
no test, no docs/STATE, no pyproject. Nothing committed or pushed. /home/user/b738 only read.
Patch: /tmp/claude-0/s/633146967856/scratchpad/build/patches/WP5-on-419c1e0.patch (sha256 345771463d1ece52…4303;
`git diff --cached --binary HEAD`; 10 files, +1,528 / -0 — insertions only, no ADR history rewritten).

## Files
- NEW docs/adr/0569-lodestar-prints-every-sheet-marked-or-one-sheet-that-says-so.md (lane P + R-199 / R-201 not-loaded
  sheet, floor 456 = 97 + 133 + 38 + 188, PW-DIAG / PW-CHECK / PRT-B / PRT-V, limits incl. R-201's two print limits and
  the A5 200 % / A6 140 % two-sheet case, PRT-V T1-T8 to WP-3, CI's Chrome for Testing 160.0.8195.19 / playwright 1.66.0).
- NEW 0570-…within-bounds-it-names.md (R1-R4 + R34-FIX1 / RV1 / V2 (P1, P2, X1, X2 as re-ruled, 2,734), SRC-FIX / SRC-RV,
  RVT; four POLARIS shared modules; R-194 OUT items; Q3's measured cost with question 3 open).
- NEW 0571 (DD; CI on 9ac9c8b CANCELLED per R-195; R-189 equivalence fall; DELIVERY-PROBE item 1 disclosed).
- NEW 0572 (RS), 0573 (CONV; E-08-T3 per R-197 (2); X-2 per R-194; the R-133 -> R-135 lead error), 0574 (icon = drawing A
  by the stated default; questions 1 and 2 open).
- NEW 0575-lodestar-2-5-0-…-close-out-lanes.md — the UMBRELLA: what 2.5 is, lane index, stages A / D1 / R10 / B0-B11 / C /
  D2 (G1-G6) / merges / E, lanes S / X / C' / JOIN, the last src loop (E-10-F1 with 0 of 2,670,668,000; the two shown
  sentences), POLARIS changes, what fell + the lead's own errors (R-133, R-189, R-190, R-191, R-193, R-196, R-198/199),
  the follow-up list, the work-list count, the folded contract (D1-D7, flag index G1-G51 + R-L1, assumptions), UNVERIFIED,
  routing as run, open operator questions; Appendix A = CONTRACT.md lines 22-185 VERBATIM (checked by script: equal).
- AMENDED (an "Amended 2026-12-18 by ADR-…" block after the Status line, the text kept as written — ADR-0557's convention):
  0541 (§1 by 0571; §6 / §7 by 0574, incl. §6's false pixel-test claim), 0543 (printguard.js served, by 0569), 0545 (the
  capacity "left off by name" rule, by 0575).

## Checks run (QC-1)
- ADR tests in my tree: tests/test_state_docs.py + tests/test_standing_rules.py + tests/audit/test_audit_20260923_doc.py
  + tests/web/test_docs.py: "3 failed, 10 passed, 16 xfailed" — the 3 are EXPECTED (highest ADR 0575 not yet in HANDOFF /
  SESSION-LOG / NEXT-SESSION-PROMPT: the lead's WP-6). Control (red-first): the same modules with my 10 files held out:
  "18 passed, 16 xfailed". test_adr_numbers_are_unique and test_standing_rules' title guard pass with mine.
- Pre-commit hook (`bash .githooks/pre-commit`) over the staged 10 files: rc 0.
- Tree facts re-checked on 419c1e0: VERSION 2.5.0; pyz sha256 4f34c4f2…cf1b, 2,016,613 B, 60 members; MIN_PASSED 456 and
  ci.yml 456; NOT_LOADED / BOOT_RETRIES; FIRST_DRAWN / LAST_DRAWN / OUTSIDE_DRAWN; MAX_JSON_DEPTH 64; _ESCAPES_PER_MATCH 256;
  Decimal(repr(part)) half up; duration_day's except ArithmeticError; setUTCFullYear in both scripts; printguard.js in
  STATIC_ASSETS; ICON "-compass"; lodestar.ico 11,281 B; SWEEP_AFTER_S = 180 + 120; Deck "NOTHING left off"; pyproject
  1.0.320; main 1.0.320 (API); open PRs' ADR files (#748 0558, #751 0562, #752 0560, #753 0561; #750 edits 0556).
- RE-RUN by me: the UTF-16 defect (CONTRACT 3a) on 419c1e0 — POLARIS's importer: UTF-8 "Café" (control) vs UTF-16-LE no
  mark "Caf뿯½" READ; LODESTAR's reader REFUSES the same bytes by name. Work-list counts recomputed from worklist.json
  (335 in areas = NUM 200 + LAW1 135; 1,102 never re-checked one by one).
- CI on 419c1e0 read 16:27Z: 7 of 11 check runs success (print marking among them), 4 in progress.

## Findings
- NOTE: every figure in the lane ADRs is the RETURN's / ruling's (testimony); the drafts' figures I spot-checked against
  P-FIX4 / P-RV4 / R12-FIX4 / R12-RV3 / R12-V2 / DD-V2 / DD-RV2 / ICON-B RETURNs matched.
- TEXT: TEST-BUILD.md says both DELIVERY-PROBE issues are "also in the released 2.4.0"; DELIVERY-PROBE measured 2.4.0 only for
  item 1 ("I did NOT measure the released 2.4.0 on this input" for item 2). Written as UNVERIFIED in ADR-0570 limit 14.
- NOTE: package version — left as "the close-out's version above main's (main 1.0.320 on 2026-12-18)"; no number fixed.
- NOTE: EF-SCOPE's other amendments (ADR-0554:67 "junction class", ADR-0556's LOCALAPPDATA paragraph) were NOT made: not
  verified by me; not in the task's list.

## lead_ruling_needed
DELIVERY-PROBE's two pre-existing PRODUCT findings (typed data date digit by digit; year 0002-0099 labels read as 20yy)
are placed by NO ruling through R-201 (in 2.5.0 or the follow-up). The ADRs record them as "not placed — the lead rules"
(0570 limit 14, 0571 limit 8, 0575 §7). Rule in or out; the ADR lines then need one word changed.
