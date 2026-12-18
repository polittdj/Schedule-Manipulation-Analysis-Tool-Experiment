# FF-v2 RETURN — 2nd independent LAW 1 verify of R-69 / ADR-0566 (print guard), W = wt/ff from 59ca3053 — PASS
Notes: notes/ff/FF-v2.md. My oracle + logs: scratch/FF-v2/ (serve.py, oracle.py, screen.py, screen2.py, raster2.py, out_*.log;
base = git archive 59ca3053; red/ m1/ m2/ = scratch copies). Session of my own: jacked_up_schedule_1/2 + TP3 (committed fixtures).
## Diff (git diff 59ca3053 + status, every changed line read): all files belong to the task
printguard.js (new), base.css guard block, chrome.py (_PRINT_GUARD_NOTICE, _print_guard_html, script + notice in _LAYOUT),
launch.py (same), app.py re-exports, i18n term (es/fr/de/pt), test_axis_titles EXEMPT, pyproject 1.0.318, 9 installers, new test
module, ADR-0566, HANDOFF/ARCHIVE/SESSION-LOG/LESSONS/NEXT-SESSION-PROMPT. Only _LAYOUT and launch.py load base.css; every HTML
route returns through _page or _launch_html; no JS resets <html>'s class; no product-side browser printing.
## LAW 1 — my oracle (poppler pdfinfo/pdftotext crop of the content area/pdftoppm), oracle RED first on 59ca3053: 24/24 faults
- Not-Chromium, 320 prints, 0 faults: CUI/en 8 pages (/, /help, /analysis/TP3 [14 sheets as served], /evolution, /launch,
  /settings, /briefing, /onepager) x {userAgentData deleted, faked Firefox brand list, Chromium 130 list} x 4 themes x Letter/A4,
  backgrounds off (+ on for the deleted case); UNCLASSIFIED/en and CUI/es: /, /help, /analysis, /launch x 4 themes x Letter/A4.
  Every print: ONE sheet, content area first and last line = the session's bar text, between them exactly the notice (Spanish in
  es), nothing else on the whole sheet, guard never lifted. Raster: the 7 _page routes give ONE byte-identical guard sheet per
  (session, theme, size, bg) - the sheet is page-independent, so no content ink; /launch its own (bg on: boot ground fill, no text).
- Scripting OFF in Chromium: 30 prints (3 sessions x 5 pages x Letter/A4) each ONE marked notice sheet - the fail-closed cost,
  as the ADR states (Chromium with JS off cannot print a page).
- Chromium as served, W vs 59ca3053, 104 papers (8 pages x 4 themes x Letter/A4, bg on x 8, UNC + es x 3 pages x 2 themes):
  sheet counts equal, pdftotext equal on every sheet (version string normalised), W lifted everywhere. Raster with B's version
  text rewritten 317->318: /, /launch, /settings identical; /onepager and jarvis "/" sheet 1 vary between two prints of the SAME
  tree (noise). Unchanged sheet for sheet.
- Screen, W vs B, 48 runs (6 pages x 4 themes x Chromium / not), every element box + full computed style + html/body pseudos:
  equal but for classes that differ equally W1-vs-W2 and B1-vs-B2 (sf-nudge pulse, jarvis scanline animation, late .cf-title/.cf-tip)
  and /settings' version text width; notice display none 0x0 everywhere.
## Teeth
- New module: 40 passed default fonts (60 s), 40 passed CI fonts (56 s). On 59ca3053 + module: 36 failed / 4 passed by name
  ("prints 21 sheets, not one", "no notice on any sheet"; /launch "no notice on the sheet" + content + 2.6:1); the 4 passes are
  the 3 keep-guard brand lists and the lifts-everywhere twin (truth the old tree shares).
- My mutants: M1 the notice printed even when lifted (html:not(.sf-print-marks) dropped from the notice rule) -> 5 red
  (test_chromium_prints_every_sheet_as_before x4: 'sheet 21 of 21 differs'; the css-guard-removed twin). M2 floor '>' 131 ->
  brand case chrome-131 red by name.
## Gate / docs
ruff check . 0 · ruff format --check . 0 (1485) · mypy src/ 0 (190) · bandit exit 0 · node --check printguard.js 0 · #756 module
30/30 each font set · airgap/CSP/sec/state_docs/standing_rules/i18n/axis/monolith 226 passed 3 skipped · egress/resolver/pyz 66 ·
boot/launch/print_noprint/no-inline-handlers/chartframe order 59 · tests/installer 75. Nine installers embed one wheel (2,187,553 B,
sha256 4ce32b54...) whose 283 package members == W src byte for byte. LODESTAR --check current. HANDOFF rotated verbatim (7,191 B,
one (prior)); ADR-0566, SESSION-LOG, NEXT-SESSION-PROMPT, 1.0.318 true to what I measured. W untouched by me.
## Defects (all TEXT, backlog; none PRODUCT, none TEETH)
- TEXT: printguard.js:5 "A browser that does not paints the two in-flow marking bars" | read | "A browser without them prints the two..."
- TEXT: i18n de "Drucken Sie diese Seite aus Microsoft Edge oder Google Chrome." | read | "... mit Microsoft Edge oder Google Chrome."
- TEXT: the notice tells an Edge/Chrome user whose guard stays (Chromium < 131, scripting off) to print from Edge or Chrome |
  JS-off run above | optional wording "a current Microsoft Edge or Google Chrome with scripting on" (operator's wording call).
## Observations (no ruling asked)
- In a real margin-box-less browser the bottom bar sits directly under the notice (top of the sheet), not at its foot: order
  top / notice / bottom holds; the sheet carries no content.
- UNVERIFIED (no Firefox/Safari/Edge/Chrome here): real prints, brand lists, Chromium 131 as the margin-box floor, and reader-view
  prints (a reader mode drops the page's CSS; not testable here).
lead_ruling_needed: none.
