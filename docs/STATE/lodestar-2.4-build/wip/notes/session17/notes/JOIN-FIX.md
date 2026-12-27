# JOIN-FIX — lane JOIN fixer (R-149), session 17, lead A183. Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
T = $B/wt/JOIN (detached 019c7e4, contains merge 13054b3 of main ad6bfebe). Started 2026-12-11 21:41Z (date -u).
Import trap proved: PYTHONPATH=T/src:T/tests python -c "import schedule_forensics" -> T/src/schedule_forensics/__init__.py. Playwright 1.63.0.

## QC-3 assumptions (to attack on the unchanged T)
A1 the deck strips are `.cui-banner.<marking>[.bottom].op-print-mark` built by onepager_links.js strip(), INSIDE .op-print-page (not body children) -> rule B (`body>.cui-banner`) does not reach them.
A2 their print ink comes from hud.css/base.css theme `.cui-banner.cui` rules (theme colour), kept by print-color-adjust:exact.
A3 LODESTAR does not load base.css/app.css (shell links lodestar_tokens.css + lodestar_studio.css only; strips there are .ls-print-mark) -> LODESTAR unaffected, no archive member.
A4 the CI reds reproduce here on Chromium 158 (lead: 9 failed on 019c7e4).
A5 body's print ink is black on white in every theme (base.css A5 block `body{background:#fff;color:#000}`) — candidate inherit source.

## QC-3 results (unchanged T, 21:43-21:46Z)
A1 HOLDS (onepager_links.js strip(): className = banner.className + " op-print-mark", appended inside .op-print-page).
A2 HOLDS: measured strip ink on T = ['rgb(255, 255, 255)', 'rgb(80, 43, 133)'] (hud.css .cui-banner.cui) vs banners ['rgb(0, 0, 0)', 'rgb(255, 255, 255)'] (rule B).
A3 HOLDS by reading: lodestar_shell links only lodestar_tokens.css + lodestar_studio.css; server STATIC_ASSETS css = tokens/studio/launch; LODESTAR strips are .ls-print-mark. -> no LODESTAR change, no archive member.
A4 HOLDS: `pytest tests/web/test_onepager_deck_browser.py` on T: "24 failed, 39 passed in 108.75s" — all 24 at :580 (inks == banners). (CI's 32 on CfT 160; here 24 on 158.)
A5 FELL as a ONE-SOURCE route: `test_the_source_line_prints_in_an_ink_that_reads_on_white` pins `.op-print-page` background TRANSPARENT,
   so a strip cannot INHERIT the body's white ground through its sheet; `background-color` does not inherit. No route in app.css
   gives the strip a white ground of its own without a literal #fff = a second copy of the colours (R-149 forbids).
=> The ONE-SOURCE requirement needs a shared selector in base.css (rule B's ink). Brief: "then say so first: STOP". STOPPED, T UNEDITED.

## Measured candidates (in scratch COPIES, not T)
A (base.css, one source): rule B's ink moved out of `body>.cui-banner{…}` into ONE shared rule
   `body>.cui-banner,.cui-banner.op-print-mark{color:#000!important;background:#fff!important;border:0!important;box-shadow:none!important}`
   (the _BAR_INK literal still occurs exactly once, so the marking module's mInk twin still finds it and now whitens the strips too).
   deck file: "63 passed in 113.14s".
B (app.css only, a second copy): `.op-print-mark{…;color:#000!important;background:#fff!important;border:0!important;box-shadow:none!important}`
   deck file: "63 passed in 109.80s". Drift guarded only by the deck test's inks == banners assert.
A also: tests/web/test_cui_marking_every_sheet_browser.py "89 passed in 161.76s"; tests/web/test_print_guard_non_chromium_browser.py "122 passed in 117.62s" (copy mA).
Diffs: /tmp/claude-0/s/802787920585/scratchpad/build/scratch/JOIN-FIX/candidate-A.diff, /tmp/claude-0/s/802787920585/scratchpad/build/scratch/JOIN-FIX/candidate-B.diff (scratch: lost with the container; the text of A is above).
NOT DONE (waits for the ruling): the edit in T, mutant, the rest of the gate files, lodestar browser files, precommit, ruff/format, the real-dialog print, screen computed-style check.
RECOMMENDATION: A (true one source; base.css's rule B text is ALSO main's — the edit diverges #738's base.css from main by one split rule; the _BAR_INK twin keeps count 1).
STATUS STOP 21:53Z: lead_ruling_needed = A (edit base.css rule B: shared selector) or B (a copy in app.css).
