# FF-v1 RETURN — independent verify of R-69 / ADR-0566 (print guard), W = wt/ff from 59ca3053 — PASS
Notes: notes/ff/FF-v1.md. Oracle + logs: scratch/FF-v1/ (serve.py, oracle.py, out_*.log, dbg*.py, base59 = git archive 59ca3053).
## Diff (git diff 59ca3053 + status): every file belongs to the task; every changed line read
printguard.js (new), base.css block, chrome.py (_PRINT_GUARD_NOTICE, _print_guard_html, _LAYOUT), launch.py, app.py re-exports,
i18n term, test_axis_titles EXEMPT, pyproject 1.0.318, 9 installers, new test module, ADR-0566, HANDOFF/ARCHIVE/SESSION-LOG/
LESSONS/NEXT-SESSION-PROMPT. Served HTML W vs B: only + the script tag and + the notice div (/, /help, /analysis, /launch).
## LAW 1 — my own oracle (poppler pdftotext/-bbox + pdftoppm raster; my session: TP4 v1-3 + TP5 fixtures)
- Non-Chromium (init: delete userAgentData; fake Safari brand list; Chromium 130 list): 240 prints — /help, /analysis/TP5,
  /evolution, /settings, /, /launch, /briefing; CUI, UNCLASSIFIED, Spanish; 4 themes; Letter + A4; backgrounds off/on: EVERY
  print ONE sheet, marking first and last line, 2 in-flow bars with the session's text, the only other text = the notice (Spanish
  in es). 224 raster-clean; 16 = /launch with backgrounds ON: a uniform boot ground fill (one grey value), no content.
- Chromium as served, W vs B (59ca3053), /api/system frozen, version text equalised: 48 papers (8 pages x themes x Letter/A4):
  sheet counts equal, pdftotext equal on every sheet, raster equal except "/" sheet 1, where W and B produce the SAME 3 hashes
  over 4 prints each (animated shape): unchanged sheet for sheet.
- Screen, W vs B, every element box + sorted computed style: /help, /, /launch x 4 themes x chromium/not; /analysis x3: equal.
  /analysis jarvis: only the DOM ORDER of 17 hidden .dcma-tip-float divs (appended mid-parse) differs; the multiset of
  (element, box, style) is identical. Notice display none, 0x0 everywhere.
- JS OFF in Chromium: /help, /analysis, /launch each ONE sheet, marking + notice (the fail-closed cost; ADR states it).
- A chart in Fullscreen API on /analysis (simulated non-Chromium): still ONE clean sheet.
## Teeth
- New module: 40/40 default fonts, 40/40 CI fonts. On my 59ca3053 archive: 36 failed / 4 passed by name ("prints 21 sheets, not
  one", "no notice on any sheet", One-Pager 6/5 sheets, /launch "no notice on the sheet" + content); the 4 passes = 3 keep-guard
  brand lists + lifts-everywhere twin (truth shared by the old tree).
- My mutants (scratch copy): guard selector cut to body>main -> 10/10 guard tests red ("no marking bar at the bottom of the
  sheet", "the sheet holds more than the notice"); !important dropped -> every guard test red (HUD / boot content prints).
## Gate / docs
ruff check . 0 · ruff format --check . 0 (1485) · mypy src/ 0 (190) · bandit exit 0 · node --check printguard.js 0 ·
CSP/airgap/sec/egress/state_docs/standing_rules/i18n/axis/monolith 202 passed 3 skipped (axis INCIDENTAL_SVG) · #756 module
30/30 each font set · print_noprint + ui_control_effect_census 60 passed · tests/installer 75 passed · wheel in the .sh/.command
installers == W src byte for byte (289 members, printguard.js in) · LODESTAR --check current · HANDOFF rotation verbatim
(scripted), one (prior), 7.2 KB · ADR-0566, SESSION-LOG, LESSONS, NEXT-SESSION-PROMPT, 1.0.318 agree with what I measured.
## Defects
- TEXT: printguard.js line 5 "A browser that does not paints the two in-flow marking bars" | read | "A browser without them
  prints the two in-flow marking bars" (backlog; no behaviour).
UNVERIFIED (as the ADR says): no real Firefox/Safari/Edge/Chrome print; brand lists and Chromium 131 = documentation.
lead_ruling_needed: none.
