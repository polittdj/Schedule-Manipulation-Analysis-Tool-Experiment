# FF-v1 notes (independent verifier, R-69 / ADR-0566) — 2026-12-09
W diff vs 59ca3053 read: printguard.js (new), base.css block, chrome.py (_PRINT_GUARD_NOTICE, _print_guard_html, _LAYOUT),
launch.py, app.py re-exports, i18n term, test_axis_titles EXEMPT, pyproject 1.0.318, 9 installers, docs, ADR-0566, new test.
Own oracle: scratch/FF-v1/{serve.py,oracle.py} — poppler pdftotext/-bbox + pdftoppm raster; servers W cui/en :18701,
B(59ca3053 git archive) cui/en :18702, W unc/en :18703, W cui/es :18704. Session: TP4 v1-3 + TP5 (committed fixtures).
- served HTML W vs B: only + printguard.js script and + notice div (all pages incl /launch). OK
- oracle norm bug (letter-spaced text) fixed before trusting; guard run started.
- GUARD run (out_guard.log): 240 prints (W cui/en 7 pages x themes x noUAD/fakeSafari/chromium130; unc/en + cui/es 3 pages x 4 themes;
  Letter/A4, bg off/on): EVERY print 1 sheet, marking first+last line, in-flow bars 2, non-marking text == notice (es in Spanish).
  224 fully clean; 16 = /launch bg=True: non-white raster outside text = uniform boot ground (one gray value, launch_bg-1.png): no content.
- chromium W vs B run started.
- CHROMIUM W vs B (out_chromium.log, /api/system fixed body, B HTML 1.0.317->1.0.318): 48 combos (8 pages x themes x Letter/A4):
  sheet counts equal everywhere, pdftotext per sheet equal everywhere; raster equal except "/" sheet 1, where W and B each
  produce the SAME 3 raster hashes over 4 prints (dbg5.py): noise (animated shape), not the change. lifted=True everywhere.
  (oracle bugs fixed first: route precedence let real /api/system through; version text.)
- statics: ruff 0, format 0 (1485), mypy 0 (190), bandit 0, node --check printguard.js 0.
- SCREEN part1 (out_screen_part1.log): /help x 4 themes x chromium/noUAD + /analysis console chromium/noUAD: W==B every element
  box + sorted computed style (scripts, .sf-print-guard, transient .cf-tip excluded; html class label excluded), notice display none 0x0.
  (oracle bugs fixed first: unsorted custom-prop order; cf-tip transient.) part2 running (/launch, / x4 themes x2 modes, /analysis x2).
- docs: HANDOFF rotation verbatim (scripted check), 1 (prior) heading, 7.2 KB; ADR-0566 read.
- SCREEN part2: /launch, / x4 themes x chromium/noUAD index-equal; /analysis daylight noUAD equal; /analysis jarvis chromium:
  index-misaligned ONLY by DOM order of 17 hidden .dcma-tip-float divs (appended mid-parse; in W sometimes before the notice) —
  sorted multiset of (label, box, full computed style) W==B exactly (dbg8.py). Timing noise of the extra head script, no box/style change.
- JS OFF in Chromium (W): /help, /analysis, /launch each ONE sheet, notice + marking (fail-closed cost, as ADR states).
- next: pytest new module W default fonts / CI fonts; red on base59; my mutant; #756 module; gate tests.
- pytest new module W: 40 passed default fonts (62.5 s), 40 passed CI fonts (56.9 s). On base59 (my git archive): 36 failed 4 passed,
  by name ("prints 21 sheets, not one", "no notice on any sheet", onepager 6/5 sheets, /launch "no notice on the sheet"+content).
- MY mutants (scratch/FF-v1/mut): guard selector body>main only -> 10/10 guard tests red "no marking bar at the bottom" + "holds more
  than the notice"; !important dropped -> red on every guard test (HUD/boot content print). Both load-bearing.
- fullscreen chart (/analysis, cf-frame in fullscreen, noUAD): still ONE clean sheet (Chromium only; Firefox UNVERIFIED).
- #756 module 30/30 default + 30/30 CI fonts; print_noprint + ui_control_effect_census 60 passed; CSP/airgap/sec/egress/state_docs/
  standing_rules/i18n/axis/monolith 202 passed 3 skipped (axis INCIDENTAL_SVG); tests/installer 75 passed; wheel in .sh/.command
  installers == W src byte-for-byte (289 members, printguard.js in); LODESTAR --check current; W untouched by me.
- TEXT: printguard.js line 5 "does not paints". No PRODUCT / TEETH defect. STATUS PASS.
