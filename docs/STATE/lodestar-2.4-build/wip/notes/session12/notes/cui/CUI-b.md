# CUI-b notes — every printed sheet carries the CUI marking (R-56)

W = /tmp/claude-0/s/140378229121/scratchpad/build/wt/cui, base c04193ae (v1.0.313). Chromium 158.0.8127.88
(headless shell, /opt/pw-browsers). Probes + PDFs: /tmp/claude-0/s/140378229121/scratchpad/build/scratch/CUI-b/.
Candidate CSS was APPENDED to the served /static/base.css by page.route — the CSP stays in force.

## Reproduction (pristine c04193ae, pdftotext per sheet, marking counted case/space-insensitively)
- /help Letter+A4: 21 sheets, counts [1,0x19,1]. /onepager no-slide window: Letter 6 [1,0,0,0,0,1], A4 5 [1,0,0,0,1].
- /analysis/TP5: 11 sheets [1,0..0,1,0] — the LAST sheet carries NO marking (content after the bottom banner).
- / (home) Letter: 4 sheets [1,0,1,0]. So "first and last only" understates it: some pages' last sheet is unmarked too.
- lead's noslide.py compares case-sensitively against pdftotext text that is UPPERCASE (text-transform) so it
  prints False everywhere; otherpages.py (uppercased) reproduces [1,0x19,1] on /help.

## QC-3 — load-bearing assumptions, attacked
A1 Chromium paints @page margin boxes in page.pdf — SURVIVED (literal probe: 2 per sheet, every sheet, Letter+A4).
A2 string-set/string() can carry the banner's own text to the margin box — FELL (Chromium 158: no repeat; counts = baseline).
A3 position:fixed banners repeat without covering content — FELL: repeats but overlaps text on every sheet
   (overlap words 2..34/sheet); offset into the @page margin (top:-9mm) still overlaps and misses sheets.
A4 table-header/footer-group on body/banners repeats — FELL: no repeat; /analysis lost the marking entirely (25 sheets, 0).
A5 named pages (@page cui / @page unclassified, selected by :root:has(>body>.cui-banner.cui)) put the right text on
   every sheet — SURVIVED: /help, no-slide /onepager, /analysis/TP5, / on Letter+A4: every sheet 2 (3 on the sheets
   that also hold the in-flow banner); top AND bottom line of every sheet; 0 words overlapping; sheet counts UNCHANGED.
A6 UNCLASSIFIED session gets the UNCLASSIFIED text and no CUI text — SURVIVED (counts 3,2..2,3; CUI count 0 everywhere).
A7 Spanish session: banner text is data-no-i18n, unchanged English; printed == DOM banner text — SURVIVED (24 sheets, all).
A8 Playwright explicit margins 0/5mm/14mm/25mm, preferCSSPageSize, display_header_footer (Chrome's own header/footer) —
   SURVIVED: marking on every sheet in all.
A9 legibility all four themes, backgrounds off AND on — margin box 21:1 everywhere (raster, pdftoppm).
   PRE-EXISTING DEFECTS FOUND: (i) the in-flow banner without background graphics prints 3.76:1 (console/daylight/apollo)
   and ~1.03:1 in jarvis; (ii) jarvis prints near-BLANK pages: html[data-theme=jarvis] body::after (fixed, z-index:1,
   mix-blend-mode:screen scanline) whites out the page area — incl. the in-flow banner. Fix for the BANNER only (in scope):
   print-color-adjust:exact + position:relative;z-index:2 → 10.37:1 / 14.41:1 (jarvis raster shows the bar).
   Hiding the overlay in print restores all jarvis content (measured) — BEYOND the task → lead ruling, not done.
A10 std-lib PDF reader (xref + /Length streams + ToUnicode CMaps) agrees with pdftotext per-sheet marking counts on all
   16 dumped PDFs (pristine + candidate) — SURVIVED; char totals within 0.3%.
A11 screen unchanged — naive cross-load snapshot diff is noisy (sysmon meters, lazily built tips); use an in-page
   toggle (same DOM, rules removed/restored) — see below.
Also seen (pre-existing, RECORD): the sysmon telemetry HUD prints on sheets (fixed) beside the bottom banner.
