# CUI-b RETURN — BUILT (R-56: every printed sheet carries the marking) · ADR-0565 · v1.0.317

W = /tmp/claude-0/s/140378229121/scratchpad/build/wt/cui, branch claude/cui-marking-every-printed-sheet-1796752103,
from c04193ae. Nothing committed. Full notes: /tmp/claude-0/s/140378229121/scratchpad/build/notes/CUI-b.md.

## Changed in W (16 files + 2 new)
- src/schedule_forensics/web/static/base.css — ONE new @media print block (31 lines): @page margin boxes
  @top-center/@bottom-center (bold 8pt, uppercase, #000) inside @page cui / @page unclassified, chosen by
  :root:has(>body>.cui-banner.cui|unclassified){page:...}; in-flow bars print-color-adjust:exact + position:relative;z-index:2.
  chrome.py NOT touched. LODESTAR untouched (base.css not a member; --check current 1,275,244 B).
- NEW tests/web/test_cui_marking_every_sheet_browser.py (21 tests; in tools/browser_modules.py census; no skip).
- NEW docs/adr/0565-every-printed-sheet-carries-the-cui-marking.md; HANDOFF rotated (one # (prior), 6.4 KB);
  SESSION-LOG, LESSONS Part VIII, NEXT-SESSION-PROMPT (block + "Highest ADR 0565. Version 1.0.317.").
- pyproject 1.0.313 -> 1.0.317 (#748/#751/#753 hold 314-316); wheel 2,184,961 B; nine installers rebuilt.

## Measured (Chromium 158, page.pdf, pdftotext per sheet)
- Pristine: /help 21 [1,0x19,1] Letter+A4; no-slide /onepager 6 [1,0,0,0,0,1], A4 5; /analysis/TP5 11 with the LAST
  sheet unmarked; / 4 [1,0,1,0]. (Lead's noslide.py compares case-sensitively vs UPPERCASE pdftotext -> False everywhere.)
- QC-3 fell: position:fixed (overlaps 2-34 words/sheet), table header/footer groups (no repeat), string-set (unsupported).
  Survived: named-page margin boxes on /help, /onepager no-slide, /analysis/TP5, /, /launch, /onepager-compare, /settings,
  Letter+A4 — every sheet top+bottom, 0 overlap, sheet counts unchanged; UNCLASSIFIED (no CUI text); Spanish (24 sheets);
  margins 0-25mm, preferCSSPageSize, Chrome header/footer; 4 themes x backgrounds off/on: margin marking 21:1.
- Test instrument: std-lib PDF reader == pdftotext per-sheet counts on 16 PDFs; heights within 2pt of -bbox.

## Verified
- New module: 21 passed on W; vs scratch copy with c04193ae base.css: 21 failed + 1 error, 0 passed.
- Mutants red BY NAME (in suite): block removed (42 bands), @page cui:first (sheets 2-21 exactly), top-only (all bottoms),
  jarvis bars w/o block, block as @media all ("the screen changes"). Scratch: z-index, print-color-adjust, text 1 char
  short, #ddd ink — each red by name. Screen: in-page toggle diff of every element's box + all computed props, 4 themes: 0.
- ruff check . 0 (0.16.9), ruff format --check . 0 (1481), bandit exit 0; mypy/node --check n/a (no .py/.js in src).
  CSP/air-gap/banner/theme 22 modules: 303 passed 3 skipped 18 xfailed; state_docs+standing_rules+doc-audit: 13 passed
  16 xfailed; browser_resolver+precommit_blocklist+new module: 205 passed; tests/installer 75 passed. Full suite: NOT run.

## For the lead (NOT done — beyond R-56)
1. jarvis prints near-BLANK pages: html[data-theme=jarvis] body::after (fixed, z1, mix-blend-mode:screen) whites out the
   printed page area; @media print{...body::after{display:none}} restores content (measured). Only the bar was lifted.
2. Pre-existing before this change: the in-flow bar printed 3.76:1 (economy) and ~1:1 in jarvis — FIXED here (in scope).
3. sysmon telemetry HUD prints (fixed) on sheets beside the bottom bar.
4. tools/installer/build_installers.py shallow guard reads <git-dir>/shallow — blind in a linked worktree; it pinned
   graft boundary 60d75e93 silently. Rebuilt with SF_MPXJ_REF=163d1942... (main's ref; tree verified identical).
5. Design ruling: the two marking strings now also live in base.css (pinned word-for-word to htmlkit by a test);
   in-flow bars kept (double marking on first/last sheet = over-mark, fallback for browsers w/o margin boxes).
6. UNVERIFIED: Firefox/Safari print; the real print dialog's "Margins: None"; One-Pager slide sheets (#738) not assumed.
