# Session 19 ROUND 2 (lead A185, R-187): the three lanes' last fix loops + the COMPASS ICON lane. Plan mode is OVER: edits allowed.
$B = /tmp/claude-0/s/288750596897/scratchpad/build. Rules: CLAUDE.md QC-1/2/3; ADR-0564 (anti-weakening: no existing assert
deleted or changed without a by-name re-pin + lead note; a fixer that would change behaviour beyond its finding returns STOP);
times from `date -u`; QUOTED heredocs; no tool call over ~4.5 min (background + poll); mutants in COPIES; IMPORT TRAP: the
editable install points at /home/user/b738/src — every run sets PYTHONPATH=<tree>/src:<tree>/tests and prints the module path
once; Python 3.10 via `uv python find 3.10`; do NOT rebuild LODESTAR.pyz / installers in the lane tree ("REBUILD NEEDED");
commit nothing, push nothing. 4 CPUs shared: one pytest at a time; browser timeouts re-run ALONE once. Notes on disk as you go.
Rulings and findings: /home/user/b738/docs/STATE/lodestar-2.4-build/wip/notes/session19/LEAD-RULINGS-A185.md (R-175 … R-187)
and session19/lane-notes/ (every agent's notes; *-planmode.md = what plan mode cut short).

## LANE P — T = $B/wt/PB (f197e16 + lane P, uncommitted). Findings: lane-notes/P-V2-planmode.md + P-RV3-RETURN.md.
- P-FIX4 (Sonnet; tests / text / CI wiring only): TEETH-CI — add tests/lodestar/test_lodestar_print_sheets_browser.py and
  tests/lodestar/test_lodestar_print_guard_browser.py to ci.yml's `print-marking` job (as it runs POLARIS's two modules) and raise
  its PASSED floor to the measured total in BOTH ci.yml and tests/guards/test_print_marking_ci_wiring.py MIN_PASSED (run the four
  modules, count PASSED, set the floor to that count); every ci.yml-reading test green; show the wiring guard RED with the old
  floor/job and GREEN after. TEETH-2 — a witness that the guard block is PRINT-ONLY (on screen, non-Chromium / scripting-off,
  the app stays visible and clickable), red BY NAME on mutant g9b (`@media print` -> `@media all`) and g1 (guard not hidden on
  screen) as behaviour reds, not click timeouts. TEXT-1 (the POSITIONING comment's visibility clause: true for the children,
  not the element alone), TEXT-2 (test_lodestar_pyz.py's MEMBERS comment: printguard.js is now a member, 60), TEXT-B (the
  nothing-to-print sheet's "(one id)": six classes suffice — say what is true). Then run P-V2's owed jobs2.txt reruns (vPos,
  vForcePlain, the plain-force-without-visibility mutant; the no-layer witnesses on vForceId and the id child copy) — each RED
  BY NAME or shown equivalent. Notes $B/notes/P-FIX4.md; RETURN P-FIX4-RETURN.md.
- P-RV4 (Opus high): re-verify loop 4 (diff since loop 3 whole; witnesses red -> green; own mutants; the ci.yml floor equals the
  real count; anti-weakening). RETURN P-RV4-RETURN.md.

## DD — T = $B/wt/DD (f197e16 + DD build). Findings: lane-notes/DD-V1-planmode.md, DD-V1.md, DD-V1-RETURN.md (draft).
- DD-FIX1 (Sonnet; tests only, STOP on any src change): the 8 TEETH of DD-V1 (V4 FIRST: a witness that a Compare EXPORT
  (pptx / pdf / xlsx) draws the CURRENT's status date, red BY NAME on mutant V4; then each other surviving mutant DD-V1 lists:
  V8, V24, V19, V2, V11, V12, V16, V10, V40, V41, V13, V12b, V36 — a witness each, or shown equivalent with a printed reason)
  and DD-V1's TEXT findings. Also DD-V1's unrun V3 / V2b. Notes $B/notes/DD-FIX1.md; RETURN DD-FIX1-RETURN.md.
- DD-RV1 (Opus high): re-verify. Then DD-V2 (FABLE high): DD's SECOND verifier (NUMBERS + LAW 1), blind to the other DD notes
  until its own campaign is written: the full DD-BUILD.md STEP 2 list (1)-(8) on the final tree. RETURNs DD-RV1-RETURN.md,
  DD-V2-RETURN.md.

## R1 + R2 — T = $B/wt/R12. Findings: lane-notes/R12-RV2-planmode.md, R12-RV2.md.
- R12-FIX3 (Opus high; src TEXT in reports/xlsx_read.py only): X1 — the refusal words name no row that does not exist ("follows
  row 0"), do not call a read number unreadable (r="0"), one number format; default words, the operator's; pins by name. Then
  R12-RV2's unrun items: the gate statics in T, the 30-file battery (one file per run), its three-carrier F1 probe.
  Notes $B/notes/R12-FIX3.md; RETURN R12-FIX3-RETURN.md.
- R12-V2 (FABLE high): the NUMBERS second verifier on the final tree — R12-BUILD.md STEP 2 (1)-(8), blind until written.

## ICON — T = $B/wt/ICON (#738 head 8771201d). The operator: a NEW Desktop icon, NOT a star — "A nautical compass".
- ICON-B (Opus high): redraw `lodestar_rgba` in src/schedule_forensics/desktop_icon.py as a compass INSTRUMENT (NOT a multi-point
  rose — that reads as a star): LODESTAR's gold #F0C24B on its dark rounded square #0B1220; a round bezel ring; 4 cardinal + 4
  minor tick marks; a two-tone needle (north half red, e.g. #D9442E; south half pale/gold), a centre pivot; an "N" above the north
  tick if it stays legible (drop it below 32 px rather than smear). Same 16x supersampling, sizes 256/128/64/32/16, std-lib only.
  Regenerate src/schedule_forensics/web/static/lodestar.ico; write PREVIEWS for the operator: $B/icon/preview-256.png,
  preview-32.png, preview-16.png, and a side-by-side old-star vs compass sheet. QC-3 FIRST: (a) the pixel-pin test's mechanism
  (tests/desktop/test_desktop_icon.py) — re-pin to the new render, and ADD a witness that the icon is NOT the old star (red on the
  old render); (b) the SHORTCUT PREMISE: on a machine whose Desktop shortcut "LODESTAR" was made by an older archive (marker in the
  data folder), does a NEW archive's first run in a NEW folder — or `py -3 LODESTAR.pyz --shortcut` — REPLACE that shortcut and its
  icon? Prove on Linux (test_lodestar_shortcut.py's fresh-HOME harness) and by reading the Windows .lnk path in shortcut.py; make
  the icon FILE NAME new (e.g. lodestar-compass.ico / .png / .icns) so a cached old picture cannot show; if replacement does not
  happen, make `--shortcut` the documented step and say so. Docstrings / lodestar/README.md / shortcut.py say "compass". Gate:
  statics; tests/desktop, test_lodestar_shortcut, test_lodestar_pyz + test_lodestar_py310 on an archive rebuilt in a COPY,
  test_installers (REBUILD NEEDED in T is expected). Notes $B/notes/ICON-B.md; RETURN ICON-B-RETURN.md.
- ICON-V (Opus high): verify (diff whole; the previews look like a compass and NOT a star at 256 / 32 / 16 — read the PNGs;
  pixel pin + not-star witness red-first; shortcut replacement premise re-run; anti-weakening). RETURN ICON-V-RETURN.md.
