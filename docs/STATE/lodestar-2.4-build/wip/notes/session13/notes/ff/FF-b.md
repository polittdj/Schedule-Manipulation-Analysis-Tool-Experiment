# FF-b notes (R-69: print guard for non-Chromium browsers) — started 2026-12-09
W = /tmp/claude-0/s/307120090921/scratchpad/build/wt/ff  (branch claude/polaris-print-guard-non-chromium, from 59ca3053)
schedule_forensics.__file__ = W/src/schedule_forensics/__init__.py (verified)

## Read so far
- R-69 (LEAD-RULINGS-A179.md end): YES fix, own PR, ADR-0566, v1.0.318, fail closed.
- ADR-0565 + #756 base.css block + tests/web/test_cui_marking_every_sheet_browser.py (whole).
- POLARIS pages with base.css: chrome.py _LAYOUT (every _page route) and launch.py _launch_html (/launch boot).
  LODESTAR pages (lodestar_shell/launch) do not load base.css -> untouched. exhibits/report_html.py is a CLI file, no marking, not served.
- LODESTAR.pyz members include htmlkit.py, security.py, __init__.py -> DO NOT touch those (byte-identical guard).
- Existing print block A5: body{background:#fff;color:#000} in print -> notice can inherit black ink.
- No JS assigns documentElement.className (grep) -> a class on <html> is safe.
- i18n: translate.js reads lang from boot JSON per page render; i18n.translate(text, lang) is server-side.

## Plan (to be attacked, QC-3)
P1 static/printguard.js in <head> (early, sync): if navigator.userAgentData.brands has "Chromium" (version >= 131,
   margin boxes) -> document.documentElement.classList.add('sf-print-marks'). Otherwise nothing (guard stays).
P2 base.css: .sf-print-guard{display:none} (all media); @media print: html:not(.sf-print-marks) body>*:not(.cui-banner):not(.sf-print-guard){display:none!important};
   html:not(.sf-print-marks) .sf-print-guard{display:block!important}.
P3 markup: <div class=sf-print-guard data-no-i18n lang=..>{i18n.translate(NOTICE, lang)}</div> before the bottom bar in _LAYOUT and launch.
P4 i18n catalog entry for the notice (es/fr/de/pt).

## QC-3 on the UNCHANGED W (probes in scratch/FF-b/probes/)
(a) SURVIVED. a_brands.py, served app at http://127.0.0.1:<port>/help: isSecureContext true (loopback is a secure
    context; userAgentData needs one). brands: headless-shell (chrome_kwargs default here) [Chromium 158, Not.A/Brand 24,
    HeadlessChrome 158]; full chromium headless [Not.A/Brand 24, Chromium 158]; full chromium HEADED under xvfb the same.
    Init script `delete Navigator.prototype.userAgentData` -> 'userAgentData' in navigator === false in all three.
    UNVERIFIED here: Edge/Chrome's own brand lists (no binaries); Firefox/Safari having no userAgentData (no binaries);
    the Chromium version that first painted margin boxes (131, ADR-0565's statement) — the script requires >= 131: stricter, fail closed.
(b) SURVIVED. b_guard_css.py: candidate CSS appended to base.css by route + the notice div inserted before the bottom bar,
    /help, /onepager?empty-window, /analysis/TP5, /, /launch; console + jarvis; Letter + A4: EVERY print = 1 sheet, lines =
    [margin marking, top bar, notice, bottom bar, margin marking] — no content word.
(c) _LAYOUT head scripts (chrome.py 69-82) + launch.py head (theme.js, launch_audio.js, launch.js). Tests pin only RELATIVE
    orders (gantt < chartframe < <main>, loader tag, theme.js present); none says theme.js is first. #756's module: _BLOCK regex
    (first "\n}\n" after its @top-center), _screen_unchanged anchors "@page cui" and "body::after" must stay ONE rule each ->
    my block goes in a separate @media print block with neither string.
    Static-JS censuses (accessibility setInterval, catch-conflation .catch/textContent, axis call sites): my JS uses none.
(d) i18n: translate.js takes lang from the per-render boot JSON (switch = reload); server-side i18n.translate(text, lang)
    + data-no-i18n on the notice = the session language with JS off too, and no /api/translate round trip.
    test_i18n: every term must carry es/fr/de/pt.
Other: other print tests (test_print_noprint, ui_control_effect_census) run Chromium with JS on -> guard lifted, unaffected.
No product code prints server-side (no playwright/chromium in src).

## BUILD (done so far)
- i18n.py: catalog term (es/fr/de/pt) for the notice.
- chrome.py: PRINT_GUARD_NOTICE + _print_guard_html(state) (server-side, session lang, data-no-i18n, lang attr);
  _LAYOUT: <script src=/static/printguard.js> FIRST in head (before sfI18nBoot), {{ print_guard }} right before bottom bar.
- launch.py: same script first in head, the notice before the bottom bar.
- static/printguard.js: brands has "Chromium" with version >= 131 -> html.sf-print-marks; else nothing (fail closed).
- base.css: new block after #756's: .sf-print-guard{display:none}; @media print guard rules.
Probe c_modes.py (built tree, /help Letter): served -> class set, 21 sheets; userAgentData deleted -> 1 sheet
  [margin, bar, notice (2 lines), bar, margin]; JS OFF -> 1 sheet, the same (FAIL-CLOSED COST: Chromium with scripting
  off prints the notice, not the page).
Probe d_determinism.py: two prints of one /help page differ ONLY in the sysmon HUD (CPU/RAM %, fixed, on every sheet;
  /api/system polled every 2 s) -> the lifted-guard comparison freezes /api/system to one response in both arms.
- RUN r1 (default fonts): /launch guard sheet FAILED by name: notice "illegible: ink (0.61, 0.63, 0.65), 2.6:1" — the notice
  inherited the boot screen's grey ink. FIX: the notice carries color:#000;background:#fff + print-color-adjust:exact
  (as A5's body{background:#fff;color:#000}); the /launch and / checks now run backgrounds off AND on.
- r2: 5 twins errored (route handler with a default arg gets (route, request) from playwright) -> _rewriter() factory. Twins pass.
- r3: module 40 passed default fonts (59.8 s), 40 passed CI fonts (56.5 s).
- r4 RED on 59ca3053 (git archive -> scratch/FF-b/base59, module copied in): 36 failed, 4 passed. Faults by name:
  "prints 21 sheets, not one" + "no notice on any sheet" (/help x themes, UNCLASSIFIED, JS off), 6/5 sheets onepager,
  /launch "no notice on the sheet" + content; edge-158 / chrome-131 not lifted; strips 0 rules; the notice import.
  The 4 passes are the ones whose truth the old tree shares: chromium-130 / no-chromium-brand / no-brands not lifted,
  and the script-lifts-everywhere twin (old tree prints every sheet, no notice).
- r5 INDEPENDENT ORACLE (probes/e_cross_tree.py): same session served by 59ca3053 and by W, Chromium as served (W lifted),
  /help /onepager?empty /analysis/TP5 / /settings /launch x console,jarvis x Letter,A4: 20 of 24 papers IDENTICAL
  (every line, size, alpha, fill, run, paint). The 4 others = "/" sheet 1: text identical, ONE accent fill's extent differs
  (~3 pt) — 59ca3053 vs 59ca3053 shows the SAME difference (an animated shape): noise, not the change.
- Selection (22 files: airgap, csp_strict_scripts, sec_hardening, no_inline_event_handlers, hud_layer, app, i18n, boot_screen,
  launch_sequence, launch_invalidation, target_and_theme, axis_titles, dd_line_ledger, monolith_split_contract, title_escaping,
  accessibility, terminal_catch_conflations, r10_resources, r10_performance, observed_banner, state_docs, standing_rules):
  first run 4 failed: axis_titles census (printguard.js unbucketed -> EXEMPT), monolith re-export (chrome names -> app
  re-exports; constant renamed _PRINT_GUARD_NOTICE so isort keeps ADR-0349's comment in place), state_docs (version, docs pending),
  r10_performance panelkit jarvis [20,19] — ALSO FAILS on 59ca3053 (base59): pre-existing, not this change.
- #756's module whole: 30 passed default fonts (82.5 s), 30 passed CI fonts (75.6 s).
- r8 (after the rename): module 40/40 default (61.1 s), 40/40 CI fonts (54.8 s).
- Scratch JS mutants (f_js_mutants.py): no floor / floor 132 / any brand / /Chrom/ -> each RED on its brand case.
- v1.0.318; wheel 2,187,553 bytes sha256 4ce32b541c7630e6…; nine installers SF_MPXJ_REF=163d1942…; LODESTAR --check current.
- tests/installer 75 passed. Gate: ruff 0, format 0 (1,485), mypy 0, bandit 0, node 0; state/standing/audit/i18n/axis/monolith/
  resolver/blocklist/pyz 375 passed 3 skipped 25 xfailed; browser boot/print-noprint/chartframe/render-throw/launch-inval 39 passed.
- State docs: ADR-0566, HANDOFF rotated (ADR-0565's section -> archive top), SESSION-LOG, LESSONS Part VIII, NEXT-SESSION-PROMPT.
STATUS: BUILT. Nothing committed (the lead commits).
