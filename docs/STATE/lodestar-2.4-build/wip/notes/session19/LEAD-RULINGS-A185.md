# LEAD-RULINGS-A185 — session 19 (lead A185, Opus 5.5, effort high, Ultracode on), 2026-12-17 UTC. Wins over every brief of this session.
(R-1 … R-174 stand except where this says otherwise. Times are UTC, from `date -u`.)

## R-175 (12:41Z) — session 19's ground, measured
- `get_session`: model claude-opus-5-5, effort high, ultracode ON, context max 1,000,000 (autocompact threshold 901,600).
  rate_limit_info was NOT in the answer (the card's 12:24Z read said seven_day "allowed"): no warning seen.
- THE REPO IS PUBLIC AGAIN (API 12:41Z: private false, visibility public) — the card's 12:31Z "private true" is superseded; the
  operator acted. The lead re-ran the two refused runs (CI #2261 run 50053296784, installer-smoke #970 run 50053303223,
  rerun-failed-jobs): runners were assigned and jobs RAN (billing no longer refuses).
- New container: deps installed editable from #738's tree (/home/user/b738), playwright 1.63.0 (chromium 158.0.8127.88),
  Python 3.10.20 (uv). ba09ff5 (the old local name of #738's code) does not exist in this clone; #738's code == 35bb85e and
  P-B.patch applies clean to it (16 files): T = $B/wt/PB = 35bb85e + P-B.patch.

## R-176 (12:55Z) — CI #2261 (re-run) RED at test 3.11 / 3.13 "Types (mypy, strict)": UPSTREAM DRIFT, mypy 2.5.0. FIXED on #738
- CI installed mypy 2.5.0 (pyproject: "mypy>=2,<3"; CI #2258 on 12-12 ran an older 2.x, green on the SAME code). Error:
  `reports/onepager_compare.py:2541: Incompatible types in assignment (… tuple[tuple[float, float] | Any, ...] … variable has
  type "tuple[tuple[float, float]] | tuple[()]")`. REPRODUCED in an isolated venv (mypy 2.5.0: "Found 1 error"); mypy 2.3.1:
  "Success". MAIN carries the same line (onepager_compare.py:2031 on ad6bfebe), so any new PR to main is red the same way.
- FIX (type only, no behaviour change): `tags: tuple[tuple[float, float], ...] = (…)` on the line that first binds `tags`.
  After: mypy 2.5.0 and 2.3.1 "Success: no issues found in 195 source files"; ruff check / format clean (whole tree);
  `pytest tests/reports -k compare` 393 passed. The archive carries the module, so LODESTAR.pyz rebuilt (--check current) and
  the wheel + nine installers rebuilt (version unchanged, 1.0.319, as lane RS did on #738); test_installers + test_lodestar_pyz
  111 passed; test_lodestar_py310 11 passed.
- NOT pinning mypy below 2.5: the new check is real strictness; the floor policy (pyproject's comment) raises, it does not cap.
- MAIN: not hot-fixed from this session (no PR to main is pending; POLARIS is paused; #738 carries the fix into main when it
  merges, and a separate main PR would take an ADR number ahead of 2.5.0's). The operator is asked (default NO).

## R-177 (12:58Z) — lane R: R1 + R2 RULED and launched now; R3 + R4 wait for DD (with DD's rulings)
- Read by the lead: DESIGN-R-v2 §0, §9, §10, §11 (the rest is the builder's). MEASURED by the lead: R-proto-v2.patch (all of R1-R4)
  `git apply --check` CLEAN on f197e16 + P-B.patch (offsets only) — so R1 + R2 are disjoint from lane P on the current tree.
- RULED (R1 + R2's questions; the designer's defaults, each attacked by R-A and re-measured by R-F): Q1 YES (a non-UTF-8 DECLARATION
  is refused even over all-ASCII bytes — fidelity first: a refusal by name beats a possible misreading; cost: such a file, which
  reads right today, is refused; 0 of 42 tracked files declare it); Q2 YES (`UTF8` refused); Q5 YES for R1 + R2's words (default
  words, the operator's at close-out); Q7 BACKLOG; Q14 BACKLOG (pdf_read's 32 MiB cap unchanged); Q15 YES (width + grid bounds);
  Q11 YES (R1 + R2 now, one builder; R3 + R4 after DD's carry-in).
- ROUTING (ADR-0564): builder R12-B Opus high; first verifier R12-V1 FABLE high (strongest available — met); a NUMBERS / LAW 2
  stage, so a second verifier (Fable high) after the fix loop. Brief: $B/lanes/R12-BUILD.md; tree $B/wt/R12 = f197e16.
- Run beside lane P's fix round (4 CPUs): agents keep their runs serial; a browser timeout is re-run alone once.
