# LS-RV2 RETURN (second re-verify of loop 2, after R-113's fixer) — lane S, T = wt/LS @ 1bd831ae. 2026-12-11 04:27Z. STATUS: PASS. REBUILD NEEDED.

- (a) Diff: R-113 hunks only — `perform("marking")` refusal -> `_warn(st, page, MARKING_REFUSED)`; server `/marking` form passes the landed
  page; interop `_restored` makes the receiving session Unclassified (old line in a comment; `_SET_BY` / census untouched); new fail_closed
  landed-banner tests. No assert deleted or loosened; nothing beyond the findings.
- (b) 59 mutants on a fresh copy (`scratch/LS-RV2/second/mut2.py`): the first re-verify's 53 (LS-V2's 41 incl. its 8 survivors; Nd anchors
  re-expressed at `_warn`) + 6 on R-113 (form sentence dropped, no page, said as pass, MA, MB, interop pin reverted): **59/59 RED BY NAME**.
- (c) LS-V2-F1: marking.py 310 -> 312 cases, PRODUCT/5xx 0. R-105 / RAISE / Nd api / G1 / E1 via rv2.py: all hold, 3.10 == 3.13.
  R-113 (2) via nd_form2.py: 20/20 kept + MARKING_REFUSED on the landed banner, other page empty, one-shot; control (post-fixer-1) 20/20 moved.
- (d) e14 8/8 refused by name, 0 500; pathrule 0 on relative/empty/dot (6 on full paths: R-110 X1, accepted); listen 13/13 127.0.0.1.
- (e) Gate, T, 89 files one per run: 87 green; pyz lockstep pair (REBUILD NEEDED); pdfdetach x2 (env-only). Interop 21 passed.
  ruff / format (2278) / mypy (195) / bandit rc 0; 6 modules compile on 3.10; py310 11 passed on the copy's archive (05a63ae3).
- NOTE: the first re-verify's rv2.py read the form banner AFTER /api/state (which consumes it) — superseded by nd_form2.py.
- UNVERIFIED: Windows, macOS, real xdg-open, 3.11/3.12, non-Chromium browsers; Chromium doors probe and strace not re-run this pass.
Detail: notes/LS-RV2.md ("second re-verify"); scratch/LS-RV2/second/.
