# DESIGN-H — POLARIS hotfix (R-100 / R-104): every printed sheet carries the marking at every dialog margin

Measurer and designer H-D1 (Opus, A182's session 16). Tree `wt/HOT` = origin/main a6e81648, READ-ONLY (no tracked
file edited; `git status --porcelain` checked at the end). Probes and prototypes: `hot/probes/H-D1/`. Every number below
was printed by a command I ran in THIS container; what I did not run is UNVERIFIED. Notes first, design last.

## 0. Ground (read whole): _COMMON-S16, R-91 last paragraph, R-100, R-104 (acceptance lines), DESIGN-P-v2 §1, DESIGN-P §0-1,
ATTACK-P §0-1, ADR-0565, ADR-0566, `base.css` print blocks (lines ~214-307, ~599-602), `printguard.js`, `chrome._LAYOUT`,
`_print_guard_html`, `security._CSP`, LESSONS 2026-12-08/09.

- Import proof: `python -c "import schedule_forensics as s; print(s.__file__)"` -> `.../wt/HOT/src/schedule_forensics/__init__.py`.
- NOTE: `tests/web/browser_chrome.chrome_kwargs()` globs `chromium*/chrome-linux/chrome`; the vendored full browser is
  `chromium-1243/chrome-linux64/chrome`, so it resolves the HEADLESS SHELL here (as E-01 found).

## 1. The driver, re-created from its descriptions (DESIGN-P §0, ATTACK-P §0) — the earlier scripts are GONE

- `server.py`: POLARIS from a tree (PYTHONPATH), session = `page_space_population` `timeline-005-dense+long-tasks`
  (the print modules' own session) + `tests/fixtures/test_projects/TP5_LongSpan_Synthetic.xml` uploaded through
  `/upload` (the analysis-page fixture of `test_analysis_row_windowing_browser.py`, 121 tasks). CUI on port 8851,
  UNCLASSIFIED on 8852 (main tree).
- `dlg.py`: full Chromium 158.0.8127.88 HEADED under `xvfb-run -a -s "-screen 0 1500x1000x24"`, flags
  `--no-sandbox --disable-background-networking --disable-component-update --no-first-run`, Playwright
  `executable_path`. Page calls `window.print()`; dialog = CDP target `chrome://print/`, attached flatten:false.
  Paper, layout, margins: the dialog's OWN `<select>`s (value + bubbling `change`). Scale: the scaling select set to
  "Custom" (value 4) + `model.setSetting('scaling')`. Custom margins, background graphics, headers/footers: the
  model's `setSetting` (named). The MODEL and `createPrintTicket(...)` read back at Save and logged per run. Save
  clicked; GTK chooser accepted by XTEST Return (`xkey.py`, ctypes libXtst). HOME = a scratch dir (PDF lands in its
  Downloads). NO `page.pdf()`.
- `rd.py` (reader, independent of the DOM): `pdftotext -bbox` per sheet; words -> lines (yMin within 1.5 pt); a
  marking line = its A-Z0-9 letters contain the normalized marking; ON the sheet only when 0 <= yMin and yMax <= h;
  TOP = on-sheet marking line ending in the top 15 %, BOTTOM = starting in the bottom 15 %; `covered` = non-marking
  words whose box meets an on-sheet marking line's band.
- Feasibility (`out-feas`): `/help` Letter None -> ticket `marginsType 1, NA_LETTER, scaleFactor 100,
  headerFooterEnabled false, shouldPrintBackgrounds false`; 23 sheets; marking lines per sheet `[2,1,…,1,2]`; sheet 2's
  only marking line `(-3.2, 10.4, off the sheet)`; no bottom line on any sheet. R-100's defect REPRODUCES by my driver.

## 2. RED FIRST on main (done)
Battery `runs-main.json` -> `out-main/`, log `main.log`, summary `main-summary.txt` (`summ.py` = ticket at Save + `rd.py`).
48 dialog runs, 0 errors, every ticket read back = the setting asked (`marginsType`, `mediaSize`, `scaleFactor 100`,
`headerFooterEnabled false`, `shouldPrintBackgrounds false` = the dialog's defaults), guard LIFTED in all 48.
Pages: `/help` (CUI 8851 / UNC 8852) and `/analysis/TP5_LongSpan_Synthetic` ("tp5"). Custom = 4 pt on every side
(the model's `customMargins`; the dialog's select gives only "Custom").

| page, paper | Default (m0) | None (m1) | Minimum (m2) | Custom 4 pt (m3) |
| --- | --- | --- | --- | --- |
| help Letter (CUI = UNC) | 32 sheets, top+bottom on 32/32 | 23; **2..22 unmarked**; top line y -3.2 (off), no bottom line on any sheet | = None, sheet for sheet | = None |
| help A4 (CUI = UNC) | 30, all | 21; **2..20 unmarked** | = None | = None |
| help A5 (CUI = UNC) | 48, all | 40; **2..39 unmarked** | = None | 41; **2..40** |
| tp5 Letter (CUI = UNC) | 10, all | 11; **2..9 AND 11 unmarked** (the LAST sheet too) | = None | = None |
| tp5 A4 (CUI = UNC) | 10, all | 10; **2..9** | = None | = None |
| tp5 A5 (CUI = UNC) | 15, all | 13; **2..12** | = None | = None |

- R-100's defect REPRODUCES on main by my own driver: 36 of 36 non-Default runs under-marked, 12 of 12 Default runs
  marked. Default's lines: top 11.8-25.4, bottom 764.8-778.4 (Letter). UNCLASSIFIED: same sheets, no CUI line anywhere.
- **Minimum FAILS through the dialog's own select here** (DESIGN-P-v2 run 2 said Minimum through the select marked every
  sheet, at y -1.0 / 827.0; its kiosk route failed). On my route Minimum is None, sheet for sheet. Either way Minimum
  is NOT a safe setting; route-dependence of "Minimum" for Save-as-PDF stays unexplained (UNVERIFIED cause: Save as PDF's
  printable area may be the whole sheet, so "minimum" = 0).
- Crop LOOKED AT (`crops/red-s2-default-vs-none.png`, sheet 2, Letter): Default shows the marking top and bottom; None
  shows "Metric dictionary" at the top edge, nothing at the bottom, and the sysmon HUD (CPU/RAM/GPU/DISK) printed at
  the bottom right.

## 3. THE CHEAP WITNESS (2) — which CI-runnable route reproduces the dialog's None, sheet for sheet

`witness.py`, `witness2.py`, `cmp.py`, `cmp2.py`; PDFs in `out-wit/`. Oracle = the dialog's own PDFs of §2.
"Faithful" = same sheet count AND every sheet's marking lines (y0, y1, on/off) equal (`rd.read(...)["all_ys"]`).

| route (main's tree, `/help`, Letter unless named) | sheets | sheets 2..n-1 | faithful to dialog None? |
| --- | --- | --- | --- |
| dialog None (oracle) | 23 | unmarked; top -3.2 off, no bottom | — |
| headless shell `page.pdf(format)` (what the suite calls) | 21 | marked 11.8 / 764.8 | NO (CSS @page margin wins) |
| shell `page.pdf(format, margin 0)` | 21 | marked | NO |
| shell `page.pdf(margin 0, prefer_css_page_size=True)` | 21 | marked | NO |
| shell CDP `Page.printToPDF` margins 0, preferCSSPageSize false / true | 21 / 21 | marked | NO |
| FULL Chromium headless=new `page.pdf(margin 0)` / CDP margins 0 | 21 / 21 | marked | NO |
| shell `--print-to-pdf` CLI / FULL `--headless=new --print-to-pdf` | 32 / 32 | marked | NO (= the dialog's DEFAULT: 32 sheets, marking lines equal on every sheet) |
| **shell `page.pdf(margin 0)` + `@media print{@page{margin:0!important}@page cui{…}@page unclassified{…}}` appended to the served `base.css` by a route** | **23** | **unmarked, -3.2** | **YES** |

The injected-zero route against the dialog's None (paper given as the dialog's own size for A4 / A5: 594.96 x 841.92 /
420 x 594.96 pt; Playwright's `format="A4"` is 595.92 x 842.88 and shifts x by 1 pt):

| page, paper | dialog None sheets | injected-zero sheets | marking lines equal on every sheet | words equal (HUD live meters ignored) |
| --- | --- | --- | --- | --- |
| help Letter | 23 | 23 | yes | 23 of 23 |
| help A4 | 21 | 21 | yes | 21 of 21 |
| help A5 | 40 | 40 | yes | 40 of 40 |
| tp5 Letter | 11 | 11 | yes | 11 of 11 |
| tp5 A4 | 10 | 10 | yes | same words; x differs by 1 pt in some table cells (rounding) |
| tp5 A5 | 13 | 13 | sheets 1..12 yes; sheet 13 (the last) a block 8 pt lower; on/off status equal | 12 of 13 |
| help Letter, dialog MINIMUM | 23 | 23 (zero) | yes | 23 of 23 |
| help Letter, dialog Custom 4 | 23 | 23 (`margin:4pt!important`) | yes | 23 of 23 |
| help A5, dialog Custom 4 | 41 | 40 (4pt) | — | NOT faithful (the model's "4" is not 4 CSS pt on A5: UNVERIFIED unit) |

- So: NO unmodified CI route shows the defect (the earlier "page.pdf() does not show it" is TRUE of every plain call:
  page.pdf default, margin 0, prefer_css_page_size on/off, CDP printToPDF margins 0, the CLI, the full browser in
  headless=new). The dialog's None behaves as an author `@page` margin of 0 that beats the page's own; SIMULATING that
  (an injected `@page{margin:0!important}` for the default page and both named pages) reproduces the dialog's None
  sheet for sheet on 6 of 6 page x paper pairs (one last-sheet block offset on tp5 A5, marking status equal). That
  route is the CI witness (headless shell, `page.pdf`, no display, no poppler: the module's std-lib `_Paper` reads it).
- Its limit, named: it is a SIMULATION of the dialog's margin override, proven faithful by measurement here on
  Chromium 158 for None (and Minimum / Custom 4 on Letter); if a later Chromium's dialog stops behaving like a zero
  author margin, CI would not see it — only the headed dialog would.
- CI (`.github/workflows/ci.yml` job `browser`): `pip install -e '.[dev,browser]'` + `python -m playwright install
  --with-deps chromium` on `ubuntu-latest`; runs `tools/browser_modules.py`'s census with `pytest`, a skip = failure.
  The FULL Chromium: Playwright 1.63's `install chromium` fetches it beside the headless shell (UNVERIFIED for 1.63:
  no log read). xvfb: NOT in the workflow file; whether `--with-deps` or the runner image brings it is UNVERIFIED (no log).
  THE `browser` JOB IS NOT IN `check`'s `needs` (ci.yml: "excluded for its documented render flakes"): a red witness
  there does NOT block a merge. That is the LEAD's call (rulings list).

## 4. CANDIDATES — each a hypothesis, measured in the REAL dialog on a scratch COPY (`git archive HEAD src tests`)

Each prototype = main's tree + ONE block appended to the copy's `static/base.css`; served by `server.py` from the copy
(CUI unless named). Logs: `screen.log` (A, B, C1), `b2.log` (B2 vs B), `d.log` (D0, D1); sizes by the suite's own
std-lib reader `_Paper` (`sizes.py`: Tf x text matrix x CTM, per marking line).

| proto | the rule (print only) | dialog result (Letter 100 % unless named) | verdict |
| --- | --- | --- | --- |
| A (in-flow table groups) | `body{display:table}`, top bar `table-header-group`, bottom bar `table-footer-group` | /help None: 22 sheets, **1..21 unmarked** (the bars stop printing at all); /analysis None: **1..23 unmarked**; Default: margin boxes only | **FELL** (as ADR-0565 found: no repeat, and the in-flow bars vanish) |
| C1 (author margin wins?) | `@page`, `@page cui`, `@page unclassified` `{margin:14mm!important}` | None: 23 sheets, 2..22 unmarked (= main); Minimum: the same | **FELL** — the dialog's None overrides an `!important` author margin |
| B (fixed px bars + cloned padding) | bars `position:fixed` top/bottom 0, 11 px font, `white-space:nowrap`; `body{box-decoration-break:clone; padding:26px 0}` | /help and /analysis x Default / None / Minimum / Custom 4: **every sheet top+bottom**, content words in the bars' bands 0; A4 None: every sheet. BUT A5 at 200 % Default: the bar's line is NOT read on any sheet (117 sheets, margin boxes only: the nowrap line overflows the narrow page area) and the printed size follows the page's shrink-to-fit: **6.68 pt** on /help None, **5.5 pt** on /analysis None (main's own in-flow bar prints 5.5 pt on /analysis Default too) | mechanism SURVIVES; px sizing FALLS on narrow pages |
| B2 (B with the bar sized in vw) | font `1.6vw/1.25`, letter-spacing `.12em`, padding `.35vw 1vw`; body padding `3.6vw` | every sheet top+bottom on /help Default/None, /analysis Default, A5 None, **A5 200 % Default (103 sheets)**, Letter 50 %; printed size **9.78-9.79 pt at Letter None on /help, on /analysis AND at 50 %** (shrink- and scale-immune: vw follows the layout width), 6.7 pt on A5; /analysis None top glyph box at y -0.2 (on the paper edge) | vw sizing SURVIVES; the edge position is marginal |
| D0 (B2 at 2vw, inset 0) | font `2vw`, body padding `3.6vw` | /help None: top glyph box y -0.7 (off by the strict reader), /analysis None: top -1.3 / bottom 792.1 (both off) | **FELL** for the strict reader: a 2vw line at the paper's edge pokes out of it |
| **D1 (2vw, inset 2.6vw)** | bars `top:2.6vw` / `bottom:2.6vw`; body padding `calc(2.6vw + 3.6vw)` cloned | **every sheet top+bottom**: /help + /analysis x Default / None / Minimum / Custom 4; /help A4 None, A5 None; /analysis A5 None. Printed size 12.24 pt (Letter None), 10.65 (Letter Default), 11.89 (A4 None), 8.38 (A5 None); words in the bars' bands: only the sysmon HUD's (`DISK 6.2%`, `◉ telemetry`: a fixed overlay main prints today), no content word | **SURVIVES** (battery §5) |

Crops LOOKED AT: `crops/pB-s3-edges.png` (B: bars at the paper's edge, content below them), `crops/b2-edges.png` (B2: the
theme's purple ground printed — the bar's own colours win over an unforced `color`: specificity of
`.cui-banner.cui` / the theme rules), `crops/D1-s3-edges.png` (D1, sheet 3: /help None, /analysis None, /help Default —
the bar black on white, clear of the table; at None the cut margin-box line is still visible as a sliver at the edge;
at Default the margin-box line AND the bar, top and bottom).

(D) A CSS-only signal of "the page area touches the paper's edge": NONE found. The only print-time inputs a stylesheet
sees are the page area's size (media `width` / `height`, `vw` / `vh`), and that size mixes paper, margins and scale:
measured `100vw` (from D1's 2vw glyph size: size_pt / 0.02) = 612 pt at Letter None, 532.5 pt at Letter Default, 594.5 pt
at A4 None — so Letter Default at 100 % and A4 None at about 112 % present the same width. No media feature names the
margin type (`beforeprint` does not run on a re-layout inside the dialog — the brief's premise, UNVERIFIED by me).
So no rule can switch on only at None, and ADR-0566's guard cannot be made to engage at None by CSS: (D) FELL.

## 5. D1's breadth battery (real dialog; `c1.log`, `c2.log`; `cov.py` splits words in the bars' bands into the sysmon HUD's and the rest)

Every run below: EVERY sheet carries the marking on the sheet at the top AND the bottom (`unmarked` / `no_top` /
`no_bot` empty), and NO content word in the bars' bands unless named:

| run | sheets | bar size (pt) | words in the bars' bands |
| --- | --- | --- | --- |
| /help Letter None at 50 % / 150 % / 200 % | 9 / 50 / 64 | 12.24 at all three (scale-immune) | 50 %: HUD 20; 200 %: 18 glyph BOXES of the row below the bar touch the band (box bottom 35.6, row yMin 35) — crop `crops/s200-top.png` LOOKED AT: a clear gap, no ink under the bar -> F widens the gap (padding 6.2vw -> 7vw) |
| /analysis Letter None 50 % | 5 | 12.24 | HUD 30 |
| landscape: /help Letter None, /help Letter Default, /analysis A4 None | 44 / 51 / 15 | 15.84 / 14.25 / 16.83 | HUD 2 / 2 / 62 |
| /help Letter None, Background graphics ON | 26 | 12.24 | HUD 2 |
| /help Letter Custom 18 | 25 | 11.52 | 0 (margin-box line ON the sheet too, y 1.3) |
| /help A4 Default / A4 Minimum / A5 Default / A5 None at 200 % | 34 / 23 / 50 / 90 | 10.3 / 11.89 / **6.8** / 8.37 | 0 / 2 HUD / 0 / 0 |
| UNCLASSIFIED: /help Letter None, /analysis A4 None, /help Letter Default, /analysis A5 Minimum | 26 / 11 / 37 / 13 | — | HUD only; A5: the CUT margin-box line's letters (y -3) meet the bar's band — the off-sheet sliver main prints today, not content |
| `/` (home) Letter None, `/onepager` Letter None, `/compare` Letter None, `/launch` (boot screen) Letter None | 3 / 2 / 1 / 1 | — | HUD only |
| themes daylight / apollo / jarvis, /help Letter None | 26 / 25 / 26 | — | HUD only |
| GUARD on (init script deletes `Navigator.prototype.userAgentData`): /help Letter None, Letter Default | **1 / 1** | — | the one sheet: bar, notice, bar (pdftotext -layout) |
| GUARD on, scripting OFF (`java_script_enabled=False`, a REAL Ctrl+P by XTEST): /help Letter None | **1** | — | bar, notice, bar |

- The bar's printed size = 2 % of the page area's width, whatever the scale or the shrink-to-fit (Letter None 12.24 =
  0.02 x 612; Letter Default 10.65 = 0.02 x 532.6; landscape Letter None 15.84 = 0.02 x 792). BOUND: A5 portrait at
  Default prints the bar at 6.8 pt (the page area is 120 mm wide) — that sheet also carries the 8 pt margin-box line.
- "Headers and footers" ON did not take through the model (`headerFooter` read back false at Save in both hf runs):
  re-measured in F with the setting's `available` flag (§6).

## 6. F — THE DESIGN AS PROTOTYPED (`protoF/`: the three rules INSIDE ADR-0565's R-56 block, body padding 7vw)

`f1.log` (CUI, real dialog), every run EVERY sheet top + bottom on the sheet:

| run | sheets | bar pt | words in the bars' bands |
| --- | --- | --- | --- |
| /help Letter Default / None / Minimum / Custom 4 | 37 / 26 / 26 / 26 | 10.65 / 12.24 / 12.24 / 12.07 | 0 / HUD 2 / HUD 2 / HUD 2 |
| /help A4 None, A5 None, A5 None 200 %, Letter None 50 %, Letter None landscape | 24 / 45 / 90 / 9 / 45 | 11.89 / 8.38 / 8.37 / 12.24 / 15.84 | HUD only; A5: the off-sheet margin-box sliver's letters (y -3) |
| /analysis Letter None, A4 Minimum, Letter Default | 12 / 11 / 13 | 12.24 / 11.9 / 10.65 | HUD 26 / HUD 24 / 0 |

`f2.log` (real dialog), every run every sheet top + bottom:

| run | sheets | note |
| --- | --- | --- |
| UNCLASSIFIED /help Letter None, /analysis A5 None, /help A4 Default | 26 / 13 / 35 | no CUI line anywhere (`other` 0); words in bands: HUD / the off-sheet sliver |
| `/launch` (boot screen) Letter None, `/` Letter None, `/onepager` A4 None | 1 / 3 / 2 | — |
| GUARD on (no `userAgentData`): /help Letter None, A5 Default | 1 / 1 | the one sheet: bar, notice, bar |
| GUARD on, scripting OFF, real Ctrl+P: /help Letter None | 1 | bar, notice, bar |
| jarvis + Background graphics ON, /help Letter None | 26 | HUD only |
| Custom 18, /help Letter | 26 | margin-box line on the sheet too (y 1.3) + the bar |

- C2 (`@page{size:auto;margin:14mm!important}` on all three page rules) and C3 (`size:8.5in 11in; margin:14mm`): Letter
  None 23 sheets, 2..22 unmarked (= main); C3 Default 32 marked. **(C) FELL in every variant** (`c3.log`).
- "Headers and footers": the dialog's model reports `headerFooter.available = false` on POLARIS pages (F, Default and
  None; the main run's ticket alike: `headerFooterEnabled false` after asking for true; `hfprobe.py`, `out-hf/`): the
  checkbox can be clicked but the ticket never carries it, so "on" cannot be printed on these pages in this build. Cause
  UNVERIFIED (my reading: the page's own `@page` rules). The R-104 line "Headers and footers on or off" is therefore
  measured only as "off" (= what any user gets here).

## 7. THE SUITE ON MAIN AND ON F (one file per run; logs `pyt/*.log`)

| file | `wt/HOT` (main) | `protoF` (the design, HUD rule not yet added) |
| --- | --- | --- |
| `tests/web/test_cui_marking_every_sheet_browser.py` | `30 passed in 107.37s` | `30 passed in 107.96s` |
| `tests/web/test_print_guard_non_chromium_browser.py` | `113 passed in 135.09s` | `113 passed in 155.97s` |

So no existing assert of either print module moves: ADR-0565's margin bands, sizes, alphas, themes, the jarvis
content check, the screen check (which toggles the WHOLE R-56 block, the new rules with it) and every mutation twin;
ADR-0566's guard sheet, the hostile-rule classes, the brand lists, "Chromium prints as before" and the screen.

THE CI WITNESS, scratch form (`test_h_dialog_margins_witness.py`, copied into `mainT/` = `git archive` of main, and into
`protoF/`): `/help` and the no-slide One-Pager x Letter / A4 / A5 (the dialog's own sizes) x injected margin 0 / 4pt,
plus `/help` Letter at `scale` 0.5 and 2.0; per sheet a marking line WHOLLY on the sheet (baseline - size >= 0) in the
top 15 % and the bottom 15 %, >= 7.5 pt, 4.5:1 as printed, and no other glyph run starting inside the bar's ground.
- main: `14 failed in 26.53s` — RED by name: `sheet 2 of 23: no marking wholly on the sheet at the top` / `…bottom`,
  sheet 1 `the top marking is 6.7 pt` (the in-flow bar under the page's shrink) and `41 glyph runs under the top marking`
  (the in-flow bar's ground spans its own line — the check is right to refuse that layout only where a band is shared:
  see the note in §8).
- F without a rule for the HUD: `9 failed, 5 passed` — every failure `sheet 1 of n: 11 glyph runs under the bottom
  marking` (8 on every sheet at scale 0.5): dumped with `_Paper` -> the lines in the bar's band are `◉ telemetry`,
  `GPU—`, `DISK …%` = the sysmon HUD (`hud.css` `#sysmonDock`, fixed, right 12px bottom 34px), which prints on every
  sheet today and which the bottom bar is now painted over. Not a content row, but the witness cannot tell it from one.
- F + `#sysmonDock{display:none!important}` in the same block ("F2", `protoF/` now): **`14 passed in 25.23s`** — GREEN.
- Mutation twins of F2 (copies `mF1..mF4`, the scratch witness unchanged):
  - mF1 bars NOT fixed (`position:fixed;left:0;right:0;` removed): `14 failed` — `sheet 2 of 26: no marking wholly on
    the sheet at the top` / `…bottom` (+ sheet 1 `69 glyph runs under the top marking`).
  - mF2 the cloned padding removed: `14 failed` — `sheet 2 of 23: 204 glyph runs under the top marking` (content
    printed under the bar: the "no content covered" line).
  - mF3 the bar in px (`11px` for `2vw`): `5 failed, 9 passed` — `sheet 1 of 26: the top marking is 6.7 pt` on /help
    Letter / A4 (shrink-to-fit) and at scale 0.5; the One-Pager cases and A5 stay green (no shrink there): the size
    check catches px sizing only where a page shrinks — a builder twin must use /help or a 0.5 scale.
  - mF4 inset 0 (`top:0` / `bottom:0`): `14 failed` but by `41 glyph runs under the top marking` — the bar's OWN glyph
    runs, which the scratch check excludes by `|run top - line key| > 0.5`, a fragile tolerance. NOT a valid red: the
    builder's witness must exclude the marking's own runs by its x-extent and a 1 pt baseline tolerance, and pin the
    inset itself (glyph top >= 2.6 % of the sheet's width from the edge at margin 0), measured red on mF4 by THAT name.
- F2 re-run of both print modules (`protoF/` with the HUD rule): `30 passed in 100.22s`, `113 passed in 144.27s`.
- F2 in the real dialog (`ma.log`): /help Letter None 26 sheets, /analysis Letter None 12 sheets — every sheet top +
  bottom, **0 words of any kind in the bars' bands** (`cov.py`).

## 8. MERGE-AHEAD, measured early (R-104's lesson of 2026-12-09) — #738's One-Pager deck under F2

`ls0` = `git archive` of `wt/LS` HEAD 1bd831ae (#738's code; its `base.css` byte-identical to main's — `cmp`), `lsF` = the
same + F2's `base.css`, `lsF2` = lsF with the padding rule scoped `body:not(.op-paged)`. `/onepager` (deck K = 2), dialog:

| tree | Letter None | Letter Default | A5 None |
| --- | --- | --- | --- |
| ls0 (#738 as it is) | 2 landscape sheets, 2 marking strips each (y 1.0 and 481.7 of 612) | 2 sheets, 2 each | — |
| **lsF (F2 unscoped)** | **4 sheets, sheets 2 and 4 UNMARKED** (each 100vh slide pushed onto a second sheet by the cloned body padding; the deck's own rule hides the bars) | 4 sheets | — |
| lsF2 (padding scoped `body:not(.op-paged)`) | 2 sheets, lines identical to ls0 | 2 sheets = ls0 | 2 sheets, 2 each |

lsF2's `/help` Letter None: 26 sheets, every sheet marked. **So F2 as first prototyped would have broken #738's deck
(LAW 1, at the merge).** The design scopes the padding (Q3).

## 9. THE DESIGN (H) — the smallest true remedy measured to meet R-104's lines

ONE file of product code: `src/schedule_forensics/web/static/base.css`. INSIDE ADR-0565's R-56 `@media print{…}` block,
directly after its rule `.cui-banner{-webkit-print-color-adjust:exact;print-color-adjust:exact;position:relative;z-index:2}`
(kept), ADD (comment shortened here; the builder writes the full why):

```css
  /* R-104 (Law 1): the dialog's Margins None / Minimum / a small Custom take the @page margin, and the margin
     boxes with it, away (sheets 2..n-1 printed unmarked). The bars are therefore ALSO fixed boxes … */
  #sysmonDock{display:none!important}
  body>.cui-banner{position:fixed;left:0;right:0;margin:0!important;z-index:2147483000;
    font:700 2vw/1.25 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;letter-spacing:.12em;
    padding:.35vw 1vw;white-space:nowrap;color:#000!important;background:#fff!important;
    border:0!important;box-shadow:none!important}
  body>.cui-banner:not(.bottom){top:2.6vw}
  body>.cui-banner.bottom{bottom:2.6vw}
  body:not(.op-paged){-webkit-box-decoration-break:clone;box-decoration-break:clone;
    padding-top:7vw!important;padding-bottom:7vw!important}
```

Why each piece (each measured, §4-§8): `position:fixed` = Chromium paints the box on EVERY sheet at every margin setting
(A and C fell); `vw` = one line on any paper and a printed size of 2 % of the page area's width whatever the scale or
the shrink-to-fit (B's px fell on A5 200 %, and printed 5.5-6.7 pt under shrink); inset 2.6vw = off the paper's edge (D0's
edge line leaves the sheet; also keeps the bar clear of a printer's unprintable band — UNVERIFIED, no printer); `!important`
ink and ground = the theme rules (`hud.css` `.cui-banner.cui`, jarvis's glow) cannot win, and black on white needs no
printed background; the body's padding, `box-decoration-break:clone`, = the bars' room on EVERY sheet (mF2: without it
content prints under the bar); `#sysmonDock` hidden = the one fixed overlay in the bars' band (Q2); `:not(.op-paged)` =
#738's deck, which prints its own marked page-high sheets, is left alone (Q3, §8).

- **What a sheet shows.** Default (CSS `@page{margin:14mm}`): the margin-box line top and bottom (8 pt, as today) AND the
  bar inside the page area, top and bottom — the marking TWICE at each edge (named cost; Q1). None / Minimum / Custom
  <= ~9 pt: the two bars (12.24 pt on Letter), plus today's cut margin-box sliver at the paper's top edge. Custom 18:
  both. Guard on: ONE sheet — bar, notice, bar.
- **ADR-0565's margin boxes: KEPT** (default; Q1). They are no longer needed for any measured setting (the bars alone mark
  every sheet at all four), so ONE mechanism suffices; I keep them for this hotfix because removing them moves ADR-0565's
  whole oracle (30 tests read the margin bands) and the guard's version floor rests on them. Removal = a follow-up the
  lead may order (then printguard.js's floor must be re-justified for fixed + clone + vw, UNVERIFIED below 158).
- **ADR-0566's guard: unchanged** (`printguard.js`, the guard block, R-70/R-71's layer and id copies untouched). In a
  browser not shown to be Chromium 131+ and with scripting off it still prints ONE sheet: the two bars (now fixed at
  the page area's top and bottom) and the notice — measured (simulated browser at None and Default, A5 Default; real
  Ctrl+P with scripting off). The module's 113 tests pass on F2. Not keyed on `.sf-print-marks`, so the guard module's
  strip (`rules.filter(includes 'sf-print')` == 2) does not move.
- **The words**: the bars' own DOM text, from `chrome._cui_marking` (`htmlkit.CUI_MARKING` / `UNCLASSIFIED_MARKING`) —
  no new copy. The margin boxes' CSS copy is unchanged and still pinned (`test_each_named_page_draws_the_session_marking_word_for_word`).
  Both markings measured (CUI, UNCLASSIFIED: no CUI line on any sheet). Four themes measured (console, daylight, apollo,
  jarvis; jarvis with backgrounds on).
- **The screen**: every rule is inside `@media print`; `test_the_screen_is_untouched` (which removes and restores the WHOLE
  R-56 block — the new rules with it) and ADR-0566's screen tests pass on F2.
- **Census of print rules** (`grep -n "@media print\|@page"` over `static/*.css`, `web/*.py`, `exhibits/`): `base.css`
  A5 block (`@page{margin:14mm}`, hides, `data-noprint`, break-inside, scrollers) — unchanged, composes; `base.css` :599
  (`main,.cui-banner,.compliance-drawer{margin-left:0!important}`) — composes; `app.css` :572 `.dcma-tip`, :1254
  `.op-svg`, :1305 `.op-links…` — unaffected; `launch.css` :333 (boot screen) — `/launch` prints 1 marked sheet at None;
  `lodestar_studio.css` :454-463 and `lodestar_tokens.css` :610 — LODESTAR's pages, which do not load `base.css` (only
  `chrome._LAYOUT` and `launch.py` do: grep) — untouched; `exhibits/report_html.py` — a CLI file, no `base.css`. #738's
  deck (not on main): `app.css` `body.op-paged>:not(.op-print-pages){display:none!important}`, `.op-print-page{height:100vh}`
  — composes only with the `:not(.op-paged)` scope (§8).
- **CSP unchanged**: `security._CSP` (`style-src 'self' 'unsafe-inline'; script-src 'self'`); no markup, script or inline
  style changes. **Nothing of a schedule** is added (the bars carry the marking only; the HUD's machine telemetry leaves
  the paper).

## 10. FILES, PINS, WITNESSES, SUB-STAGES, CLOSE-OUT

- **Files**: `src/schedule_forensics/web/static/base.css` (above); `tests/web/test_cui_marking_every_sheet_browser.py`
  (the witness + twins, below); NEW `docs/adr/0568-…md`; ADR-0565 gets a dated amendment (its :132-133 UNVERIFIED line
  is REFUTED: name ADR-0568); `docs/STATE/HANDOFF.md`, `SESSION-LOG.md`, `LESSONS-LEARNED.md` (a 2026-12-1x entry: a
  "measured through page.pdf" claim is a claim about page.pdf — the dialog's margin type is a different input);
  `pyproject.toml` 1.0.318 -> 1.0.319; the wheel and the nine installers (`installer/install-tier{1,2,3}.{sh,ps1,command}`).
  Optionally `docs/DESIGN-SYSTEM.md` §6 (the bars' print form) — the lead's call. LODESTAR: `base.css` is not a member
  (`tools/lodestar/build_lodestar.py`: no match) -> no rebuild.
- **Pins that move, BY NAME: NONE measured.** `tests/web/test_cui_marking_every_sheet_browser.py` 30/30 and
  `tests/web/test_print_guard_non_chromium_browser.py` 113/113 pass on F and on F2 (on main: 30 / 113). The non-browser
  files that read `base.css` (`audit/test_audit_20260923_tst.py`, `lodestar/test_lodestar_pyz.py`,
  `lodestar/test_lodestar_server.py`, `web/test_accessibility.py` … `web/test_visuals.py`, 23 files): §11.
- **The red-first witness per behaviour, and WHERE it runs** (all in the ADR-0565 module, so CI's browser census runs
  them; headless shell, `page.pdf`, the module's std-lib `_Paper`; the dialog's None SIMULATED by an appended
  `@page{margin:M!important}` for the default page and both named pages — faithful per §3):
  1. every sheet marked wholly on the sheet, top and bottom: `/help`, no-slide One-Pager x Letter / A4 / A5 (dialog sizes)
     x margin 0 / 4pt — RED on main (scratch: 14 failed, `no marking wholly on the sheet at the top`), GREEN on F2 (14 passed).
  2. no glyph run under a bar (content clear) — twin: padding removed (mF2 red `204 glyph runs under the top marking`).
  3. size >= 7.5 pt at scale 0.5 and 2.0 and under shrink — twin: px font (mF3 red `the top marking is 6.7 pt`).
  4. the bar is a fixed box — twin: `position:fixed` removed (mF1 red `no marking wholly on the sheet`).
  5. inset: glyph top >= 2.6 % of the sheet's width at margin 0 — twin `top:0` must go red BY THAT NAME (the scratch
     check's red on mF4 was its own-run tolerance: refine the own-run exclusion to the line's x-extent + 1 pt first).
  6. the HUD does not print (Q2) — twin: the rule removed -> `glyph runs under the bottom marking`.
  7. UNCLASSIFIED (no CUI text), Spanish (bar text standard), four themes x backgrounds off/on — at margin 0.
  8. `body.op-paged` gets no padding under print (computed style; Q3) — the deck itself is #738's to pin at the merge.
  The HEADED-DIALOG proof (the simulation's faithfulness, every acceptance line) runs ONLY HERE (xvfb + full Chromium +
  XTEST): the verifiers re-create `dlg.py` / `rd.py` from §1 and re-run §2, §5, §6. CI cannot (no display in the
  workflow file; UNVERIFIED whether `--with-deps` brings xvfb) — and CI's `browser` job is NOT in `check`'s `needs` (Q4).
- **Sub-stages (ADR-0564)**: H1 BUILD — Opus high: `base.css` + witnesses 1-8 and their twins, red on a `git archive`
  of main first, green on the tree; the gate (statics + the two print modules + the 23 `base.css` readers). H1 VERIFY —
  a Fable first verifier and a Fable second verifier (LAW 1), each re-running the REAL dialog battery here and the
  twins; one fix / re-verify loop. H2 DOCS — Sonnet under the anti-weakening check: ADR-0568, ADR-0565's amendment,
  LESSONS. CLOSE-OUT — the lead: version, wheel, installers, HANDOFF / SESSION-LOG; then MERGE-AHEAD (R-104): trial
  merge into #738's head in scratch, print the deck (K = 1, 2, 3; None, Default, A5; the guarded deck simulated,
  portrait AND landscape — the bar / notice spacing there is UNVERIFIED) and LODESTAR's deck and studio.
- **Close-out obligations and the tests that enforce them**: version — `tests/test_state_docs.py::test_handoff_top_section_pins_the_current_pyproject_version`,
  `tests/web/test_version_chip.py` (the chip reads `tool_version()`); wheel + installers —
  `tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree`,
  `::test_embedded_wheel_decodes_byte_exact_with_static_assets` (`base.css` is a static asset in the wheel),
  `::test_all_families_embed_the_same_wheel`, `::test_rendered_banner_carries_the_embedded_wheels_version`; ADR + state
  docs — `tests/test_state_docs.py::test_adr_numbers_are_unique`, `::test_handoff_references_latest_adr`,
  `::test_session_log_references_latest_adr`, `::test_handoff_stays_one_pass_readable`. None built here.
- **UNVERIFIED on this machine**: a physical printer (Minimum = its hardware margins; whether 2.6vw clears its
  unprintable band at None); Firefox, Safari, Edge, Chrome stable, Windows; any Chromium but 158 (the guard lifts from
  131: fixed repeat, `box-decoration-break:clone` on blocks and print `vw` below 158 are documentation, not measured —
  failure direction if clone is missing: content under the bars on middle sheets, still marked); "Headers and footers"
  ON (the model reports it unavailable on POLARIS pages; cause unread); a pointer click on the dialog's options (change
  events used); Custom margins' unit on A5 (Letter matched 4 pt, A5 did not); A6 / B5 / Executive / Statement through
  the dialog (Save as PDF lists none; A6 would print the bar at ~6 pt); the merge-ahead's guarded deck and LODESTAR's
  pages under the hotfix; the cause of "Minimum" = None on my route vs DESIGN-P-v2's select route.

## 11. The `base.css` readers on F2 (one file per run, `pyt/F2-nb-*.log`) — no pin moves

`audit/test_audit_20260923_tst.py` 3 passed, 2 skipped, 7 xfailed (the 2 skips = "the tree is not a git work tree" —
the SAME on a pristine `git archive` of main, `mainT/`; `wt/HOT` itself: 3 passed, 9 xfailed) · `lodestar/test_lodestar_pyz.py`
36 passed · `lodestar/test_lodestar_server.py` 119 · `web/test_accessibility.py` 12 · `test_activity_drill.py` 9 ·
`test_adr0188_batch.py` 5 · `test_airgap.py` 5 · `test_app.py` 32 · `test_axis_titles.py` 35 passed, 3 skipped (main:
the same) · `test_dd_line_ledger.py` 36 · `test_gantt_consistency.py` 16 · `test_header_and_loading.py` 3 ·
`test_home_shell.py` 10 · `test_launch_sequence.py` 8 · `test_nasa_theme.py` 8 · `test_portfolio_shell.py` 14 ·
`test_responsive.py` 3 · `test_sec_hardening.py` 9 · `test_sra_view.py` 19 · `test_static_cache.py` 4 ·
`test_target_and_theme.py` 22 · `test_version_chip.py` 4 · `test_visuals.py` 28 — all passed. (Browser files that read
`base.css` besides the two print modules — `test_boot_screen_chromium.py`, `test_r10_*`, `test_r11_*`, `test_r12_*`,
`lodestar/test_lodestar_frame_browser.py` — NOT run here: H1's gate.) `wt/HOT`: `git status --porcelain` empty.

## 12. RULINGS THE LEAD MUST MAKE (my default in brackets)

- Q1 Keep ADR-0565's margin boxes beside the bars (the marking twice at each edge at Default / Custom >= ~9 pt)? [YES
  for this hotfix: no pin moves, defense in depth at Default; removal is a follow-up that rewrites ADR-0565's oracle and
  re-justifies printguard's floor.]
- Q2 Hide the sysmon HUD (`#sysmonDock`) in print — a behaviour change beyond the defect (it prints machine telemetry on
  every sheet today, over content, and the bottom bar is now painted over it)? [YES; without it the CI witness must
  exclude the HUD's box, taken from the DOM — an oracle no longer independent of the page.]
- Q3 Scope the bars' room `body:not(.op-paged)` on MAIN (a selector naming a class only #738 brings), so the hotfix
  composes with #738's deck whatever the merge order — or leave main generic and make #738's merge commit add the opt-out?
  [ON MAIN: measured — unscoped, the merge prints the deck's sheets 2 and 4 unmarked; scoped, identical to #738 today.]
- Q4 CI's `browser` job is not in `check`'s `needs`: the new LAW-1 witness would not block a merge. Add `browser` to
  `needs`, or run the new witness module in a job that is? [the lead's; ci.yml says the job is excluded for its render flakes.]
- Q5 The bar's size rule `2vw` (Letter None 12.24 pt, A4 11.89, A5 8.38, A5 Default 6.8 where the 8 pt margin line also
  prints) and the inset `2.6vw` (5.6 mm Letter, 3.8 mm A5: chosen for a printer's unprintable band, UNVERIFIED): accept
  as designed? [YES]
- Q6 The CI witness is a SIMULATION of the dialog (an injected `@page{margin:0!important}`), proven faithful here on
  Chromium 158 only; the real-dialog battery runs only on this machine. Accept that split? [YES, written in ADR-0568.]

## 13. PREMISES (each with the probe that refutes it) — status

| # | premise | probe that would refute it | status |
| --- | --- | --- | --- |
| H1 | Chromium paints a `position:fixed` box on every printed sheet at every dialog margin setting | real dialog, any sheet without the bar | MEASURED holds (F/F2: 0 unmarked sheets in ~40 runs) |
| H2 | `box-decoration-break:clone` repeats the body's padding on every sheet | remove it: content under the bar | MEASURED (mF2 red, F2 green) |
| H3 | print `vw` = the page area's layout width (after margins, scale and shrink) | bar size varying with scale / shrink | MEASURED: 12.24 pt at 50/100/150/200 % and on /analysis |
| H4 | the dialog's None = an author `@page` margin 0 that beats the page's (the witness is faithful) | sheet counts / marking lines differing | MEASURED 6 of 6 page x paper pairs (+ Minimum, Custom 4 on Letter); A5 Custom 4 NOT matched |
| H5 | nothing but the HUD is fixed and printed into the bars' bands | `cov.py` over every page printed | MEASURED: /help, /analysis, /, /onepager, /compare, /launch — HUD only; F2: 0 |
| H6 | the guard still prints ONE marked sheet (no `userAgentData`; scripting off) | >1 sheet or no bar | MEASURED (3 runs) |
| H7 | the screen does not move | the R-56 block toggle snapshot | MEASURED (`test_the_screen_is_untouched` x4 themes, ADR-0566's screen tests) |
| H8 | no existing assert moves | the print modules + 23 `base.css` readers on F2 | MEASURED (none) — browser readers other than the two modules: H1's gate |
| H9 | `!important` ink / ground beat every theme | a theme's ground or ink on the bar | MEASURED (4 themes; B2 showed the unforced bar takes the theme's purple) |
| H10 | #738's deck composes only with the room scoped off | lsF vs lsF2 | MEASURED |
| H11 | a printer's unprintable band <= the 2.6vw inset | a physical printer at None | UNVERIFIED (no printer) |
| H12 | every Chromium from 131 (the guard's floor) supports fixed repeat, block `box-decoration-break:clone`, print `vw` | an older Chromium | UNVERIFIED (only 158 here) |
| H13 | "Headers and footers" is unavailable on POLARIS pages, so "on" changes nothing | a build where the model reports it available | MEASURED `available:false`; cause UNVERIFIED |
| H14 | `beforeprint` / script cannot see the dialog's margin setting (so no script remedy) | — | UNVERIFIED (premise of the brief; not needed: the design uses none) |

## 14. FOR THE OPERATOR (plain words)

Until this is fixed, print POLARIS pages with the dialog's Margins at "Default": at "None", "Minimum" (when saving as
PDF) and very small custom margins, the pages between the first and the last print with no marking. The fix makes the two
marking bars print on every sheet at every margin setting, in black on white, and leaves room for them so they cover
nothing; on screen nothing changes.
