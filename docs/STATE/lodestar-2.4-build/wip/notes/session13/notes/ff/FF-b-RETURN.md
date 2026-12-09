# FF-b RETURN — R-69 print guard (ADR-0566, v1.0.318) — BUILT (uncommitted in W; the lead commits)
W = /tmp/claude-0/s/307120090921/scratchpad/build/wt/ff (from 59ca3053). Notes: notes/ff/FF-b.md. Probes/runs: scratch/FF-b/.
## Change
- NEW src/schedule_forensics/web/static/printguard.js: FIRST script in chrome._LAYOUT head and launch.py head; a "Chromium"
  brand >= 131 in navigator.userAgentData.brands -> html.sf-print-marks. Else (no UAD, no brand, older, exception, JS off,
  file missing) the guard stays (fail closed).
- base.css: own block after #756's: .sf-print-guard{display:none}; @media print + html:not(.sf-print-marks): every body>*
  but the 2 .cui-banner bars and the notice display:none!important; notice bold 12pt, #000 on own #fff (print-color-adjust exact).
- chrome.py: _PRINT_GUARD_NOTICE + _print_guard_html(state) (server-side i18n, lang attr, data-no-i18n) before the bottom bar;
  launch.py the same; app.py re-exports both (monolith contract); i18n.py term es/fr/de/pt; test_axis_titles EXEMPT += printguard.js.
- NEW tests/web/test_print_guard_non_chromium_browser.py (40 tests; #756's _Paper reader; non-Chromium simulated by deleting
  Navigator.prototype.userAgentData in an init script).
## QC-3 (unchanged tree)
(a) SURVIVED: brands Chromium 158 in headless shell / full headless / headed(Xvfb); 127.0.0.1 is a secure context; init delete works.
(b) SURVIVED: guard forced on -> ONE sheet on /help, /onepager(empty), /analysis/TP5, /, /launch x console,jarvis x Letter,A4.
(c) SURVIVED: only _LAYOUT and launch.py load base.css; script-order pins are relative; #756 anchors kept one rule each.
(d) SURVIVED: server-side i18n.translate + data-no-i18n. FELL on the built tree: notice inherited /launch grey ink (2.6:1,
    red first) -> own ink; two prints of one page differ (sysmon HUD) -> /api/system frozen in the comparison.
## Verification
- Module 40/40 default fonts, 40/40 CI fonts. #756's module whole 30/30 each font set.
- RED on 59ca3053 (git archive): 36 failed / 4 passed by name ("prints 21 sheets, not one", "no notice on any sheet", ...);
  the 4 passes are cases the old tree shares (3 keep-guard brand lists, lifts-everywhere twin).
- Twins red by name: guard never set (JS lifts everywhere; CSS guard removed), set in Chromium too, notice without marking,
  @media all (screen). Scratch JS mutants (no floor, floor 132, any brand, /Chrom/) each red.
- Chromium unchanged: in-suite strip-and-reprint equal on every sheet (/help, onepager; Letter, A4). Independent oracle in
  scratch: 59ca3053 server vs W server, 6 pages x 2 themes x 2 sizes: 20/24 identical; the 4 others ("/" sheet 1, one animated
  shape ~3pt) differ identically between two 59ca3053 servers (noise).
- Screen unchanged: 4 themes x chromium/not, one synchronous step. JS OFF in Chromium -> the one-sheet notice (FAIL-CLOSED COST, stated).
- Gate: ruff 0, format 0 (1,485), mypy 0, bandit 0, node --check 0; state/standing/audit/i18n/axis/monolith/resolver/blocklist/
  pyz 375 passed 3 skipped 25 xfailed; CSP/air-gap/script-order selection green; browser boot/noprint/chartframe/render-throw/
  launch 39 passed; tests/installer 75 passed. Pre-existing on 59ca3053 too: r10_performance panelkit tile [jarvis] ([20,19]).
- Wheel 1.0.318 2,187,553 bytes (sha256 4ce32b54…), nine installers SF_MPXJ_REF=163d1942…; LODESTAR --check current.
- Docs: ADR-0566, HANDOFF rotated, SESSION-LOG, LESSONS Part VIII, NEXT-SESSION-PROMPT (ADR 0566 / 1.0.318).
## For the lead (no ruling required)
- Stricter than the ruling's wording: the script also requires Chromium >= 131 (margin boxes; ADR-0565's figure, UNVERIFIED here).
- UNVERIFIED: no Firefox/Safari/Edge/Chrome print; their brand lists / lack of UAD are documentation.
