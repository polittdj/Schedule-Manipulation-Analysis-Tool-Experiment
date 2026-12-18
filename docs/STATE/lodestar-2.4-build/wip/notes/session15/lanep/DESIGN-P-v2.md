# DESIGN-P v2 — lane P (print): every physical sheet LODESTAR prints carries the session's marking

Designer, second pass (A181's fix round). Read first, whole: `notes/LEAD-RULINGS-A181.md` R-77 (1), R-79, R-89, R-91
(and R-98, which sets the full-browser flags), `lanep/DESIGN-P.md` (v1), `lanep/ATTACK-P.md`. Tree `wt/OP` at
`c664873d`, READ-ONLY and untouched (`git status --porcelain` empty after every run). Everything I wrote is under
`lanep/probes/P2/`: `dlg/` (the two dialog routes, the side probe, the prototype batteries), `tree/` (a scratch COPY of
`wt/OP` with v2 applied by `make_proto_v2.py`, its archive rebuilt in the copy), `t-*.log` (the pin census). POLARIS's
print files in `wt/OP` are byte-identical to `origin/main` `a6e8164` (`git diff --quiet a6e8164 HEAD --
src/schedule_forensics/web/static/base.css`, `printguard.js`: same). Every number below was printed by a command I
ran. What I did not run is marked UNVERIFIED.

## 1. THE DIALOG MEASUREMENT (R-91's open question) — two runs, two routes, both mine

Full Chromium `/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` (158), headed under
`xvfb-run -a -s "-screen 0 1500x1000x24"`, flags `--no-sandbox --disable-background-networking
--disable-component-update --no-first-run` (R-98). POLARIS `/help`, session `timeline-005-dense+long-tasks`
(E-01's page), served from `wt/OP` (= main's print CSS). `printguard.js` lifted the guard in every run (`lifted
True`): this is the SUPPORTED path. Reader (`dlg/rd.py`, mine): `pdftotext -bbox` per sheet, the words joined in x
order per line; a marking line counts as ON the sheet only when its box starts at y >= 0 and ends at y <= the sheet's
height; plus PNG crops of the top and bottom 40 pt, looked at by eye.

### Run 1 — E-01's probe4 route, repaired (`dlg/kiosk.py`, log `dlg/kiosk.log`)
`--kiosk-printing`, the dialog's sticky settings (`print_preview_sticky_settings.appState`: Save as PDF, marginsType
0 / 1 / 2) written into a fresh profile; the page calls `window.print()`; the preview prints at once. E-01's own probe4
failed ("NO PDF written") because it launched `chrome_kwargs()` = the HEADLESS SHELL, which has no dialog; this run
gives the full browser. Paper: the destination's default, A4 (594.96 x 841.92 pt).

| margins | sheets | marking lines ON the sheet | printed (excerpt) |
| --- | --- | --- | --- |
| Default | 30 | top AND bottom on 30 of 30 | `[[11.8, true], [814.3, true]]` on sheets 2..29 |
| **None** | 21 | **sheets 2..20: none** | `[[-3.2, false]]` on every sheet; no bottom line on any sheet |
| **Minimum** | 21 | **sheets 2..20: none** | identical to None, sheet for sheet (`[[-3.2, false]]`) |

Crops (`dlg/out-kiosk/stack-all.png`, sheets 2 and 10): Default shows "CONTROLLED UNCLASSIFIED INFORMATION • CUI" at
the top and the bottom; None and Minimum show "Metric dictionary" / table text at the top edge and nothing at the
bottom.

### Run 2 — the dialog's own controls (`dlg/ui.py` + the attacker's `printA.py`/`cdpA.py`/`xtestA.py` copied
unchanged, sha256 `26101af1…` = A's; log `dlg/ui.log`)
Each `<select>` given a value and a bubbling `change`; Save clicked; the GTK chooser accepted by an XTEST Return; the
dialog's MODEL read back at Save (`createPrintTicket`) and printed with each run.

| paper, margins (ticket at Save) | sheets | sheets with NO marking line on the sheet | top / bottom line y (pt) |
| --- | --- | --- | --- |
| A4 Default (`marginsType 0, ISO_A4`) | 30 | none | 11.8 / 814.3 |
| **A4 None** (`1, ISO_A4`) | 21 | **2..20** | -3.2 (off the sheet) / none |
| A4 Minimum (`2, ISO_A4`) | 21 | none | -1.0 (glyph box starts 1 pt above the edge) / 827.0 |
| **Letter None** (`1, NA_LETTER`) | 23 | **2..22** | -3.2 / none |
| Letter Minimum (`2, NA_LETTER`) | 24 | none | -1.0 / 777.5 |
| A5 Minimum (`2, ISO_A5`) | 42 | none | -1.0 / 580.3 |

Crops (`dlg/out-ui/stack-min-none.png`): at Minimum the top line sits on the sheet's edge and every letter is whole
and legible at 100 dpi; the bottom line is whole. At None: content at the top edge, nothing at the bottom.

### What the two runs settle
- **Margins: None — the margin boxes do not mark.** Three drivers now agree (v1's `setSetting`, the attacker's
  `change` events, mine; plus the kiosk route): sheets 2..n-1 of a multi-sheet POLARIS page carry no marking on the
  sheet. The top box's text is placed at y = -3.2 pt (off the paper) and the bottom box is not drawn. ADR-0565
  :132-133's UNVERIFIED line is REFUTED. `printguard.js` lifts the guard (Chromium 158), so ADR-0566 does not catch it.
  **This is a LAW 1 finding on `main`** (POLARIS, every multi-sheet page).
- **Margins: Minimum — route-dependent.** Through the dialog's own select, Save as PDF, Minimum marks every sheet
  (the top line at the paper's edge). Through the kiosk route, Minimum printed exactly as None (21 sheets, the same
  y on every sheet). Cause UNVERIFIED (my reading, not measured: the kiosk route's Save-as-PDF destination is written
  with `capabilities: 0`, so its printable area may be the whole sheet, making "minimum" zero). On a PHYSICAL printer
  Minimum is the printer's hardware margin, and a top line drawn 1 pt from the edge is inside every hardware margin I
  know of: UNVERIFIED (no printer, P11).
- **For LODESTAR:** margin boxes add nothing where they would be needed (they vanish at None, the setting that also
  breaks today's deck), so R-79's "margin boxes" is the wrong mechanism for LODESTAR. The in-flow, page-high sheet
  (section 4.1) holds at None, Minimum, Default and custom margins, at every paper and scale measured (sections 2, 3).

### Side probe for POLARIS's own ruling — NOT lane P's build (`dlg/fixed.py`, `dlg/fixed.log`)
A static page (`dlg/fixedpage/fixed.html`: 399 rows; two `position:fixed` print bars, top:0 and bottom:0;
`@page{margin:14mm}`) through the dialog's own controls: Letter None 12 sheets, Letter Default 13, A5 None 16 — **both
bars on every sheet** (words per sheet: `sheets lacking both bars: []` on all three). Cost measured: the bars are
painted OVER content — 10 of 340 content rows on sheets 2..n-1 overlap a bar at None, 22 of 341 at Default (crop
`dlg/out-fixed/f5.png`). So Chromium repeats a fixed element on every printed sheet at Margins None; a POLARIS remedy
built on that must also reserve the space it covers. That design is POLARIS's, not this lane's.

### Seen in passing
The kiosk run's three fresh profiles still made 7 connections to www.google.com:443 (refused by this machine's proxy,
printed by the tool) WITH R-98's three flags: those flags do not fully silence a full Chromium. LODESTAR's and
POLARIS's own processes are not involved (R-98's strace stands). A note for the lead's probe rule, not a lane P item.

## 2. THE PREMISE TABLE (v1's P1..P12, after the attack, with what I re-ran)

| # | premise | verdict | the printed line it stands on |
| --- | --- | --- | --- |
| P1 | `100vh` in Chromium print = the page area after the dialog's margins and scale: one sheet = one slide | SURVIVED (v1, A: 12/12 dialog runs + 35/35 + 144/144 page.pdf); re-run on the v2 copy | `v2-k3r-A5-100-m1 sheets 3 [(2,2,1,39),(2,2,1,39),(2,2,1,40)]`; `A5-100-m2 sheets 3` same; `v2-k3-Letter-130-m1 sheets 3 [(2,0,2,0,0,0,1,39)…]`; `A4-110-m0 sheets 3` same (mk, strips, source, task words). Bound: A6 at 200 % with a 330-char Compare source clips the bottom strip's second text line (A: `BAD A6 200 sheets 2 [1, 2]`) — section 5 |
| P2 | margin boxes do not mark at Margins None in the real dialog | SURVIVED (three drivers, two routes) | section 1: A4 None `2..20`, Letter None `2..22`, kiosk None and kiosk Minimum `2..20` |
| P3 | every LODESTAR print is bounded, so in-flow strips reach every sheet | SURVIVED for every state printed (A); a SCHEDULE's deck UNVERIFIED | A's batteries; mine: `STATE … body_children ["svg","div#lsRoot.ls-root","div.ls-print-guard","script#lsConfig",…]` — nothing in the flow before `#lsPrintPages` |
| P4 | a class-keyed margin box goes stale on the in-page switch | SURVIVED (v1 measured 3 of 3); moot for v2 (no margin boxes) | v1 4.4 |
| P5 | `printguard.js`'s brand rule is right for LODESTAR | SURVIVED (A: 12 lists, 0 mismatches; mutant `>= 0` red); for LODESTAR merely conservative | A §P5 |
| P6 | non-Chromium prints ONE marked sheet with the notice, following the in-page switch | SURVIVED in simulation, re-run on v2 | `v2-n-flip-A5-100-m1 sheets 1 [(0,2,0,2,1,0,0,0)]` and `Letter-100-m0 sheets 1` same (mk 0, umk 2, strips cui 0, unc 2, notice 1, empty 0, source 0, task words 0); real Firefox / Safari UNVERIFIED |
| P7 | scripting off: Ctrl+P prints the guard sheet | SURVIVED, re-run on v2 | `v2-ns-Letter-100-m0-key sheets 1 [(2,0,2,0,1,0,None,0)]` (a real Ctrl+P through XTEST) |
| P8 | the Google meta stops Chrome's offer; `translate="no"` alone does not | SURVIVED (A's control that fails: `translate="no"` only -> offer YES; as served -> no) | A §P8; Edge / Chrome stable UNVERIFIED |
| P9 | the pins move only by the guard's elements | **FELL** (A) — re-run on v2, section 7 | `9 failed, 893 passed` (non-browser) + `2 failed, 83 passed` (browser) on the v2 copy; the same 9 + 2 pass on `wt/OP` |
| P10 | `:has()` honoured in print | SURVIVED, re-run on v2 | `v2-launch-Letter-100-m1 sheets 1 [(2,0,2,0,0,1,None,0)]` (the "nothing prints" sentence once) |
| P11 | a real printer's Minimum behaves like a small custom margin | **UNDECIDED** (no printer) | — |
| P12 | Chrome / Edge stable behave like Chrome for Testing 158 | **UNDECIDED** (no binary) | — |
| P13 (new) | Margins Minimum marks every POLARIS sheet | **FELL as a general statement**: true through the dialog's select (Save as PDF), false through the kiosk route | section 1 |
| P14 (new) | the guard's notice can be legible with tokens only (no `#000` / `#fff`) | SURVIVED | `v2-n-flip` sheet, crop `dlg/out-v2-n-flip/guard-sheet.png`: `--text-primary` `#0C1420` on `--bg-panel` `#FFFFFF` under print = 18.48:1 (computed from `lodestar_tokens.css:641-662`); the colour census stays green (section 7) |

## 3. WHAT FELL, AND HOW THE DESIGN CHANGES

1. **v1 5.2's pin list was incomplete (P9).** Re-derived by running, on the v2 copy: 9 non-browser + 2 browser pins
   move, listed BY NAME in section 7. v1 missed `test_lodestar_launch.py:141/:154` (marking count 2 -> 4) and
   `test_lodestar_pyz.py:638` (crlf); H moves +5, not +4 (599 / 883). The census of colour literals does NOT move in
   v2 (see 2).
2. **v1 4.3's "the notice black on its own white" as `#000` / `#fff` is replaced** by the print tokens
   (`color:var(--text-primary);background:var(--bg-panel)`): under print every view's tokens are the Bright values
   (`lodestar_tokens.css:641`), measured 18.48:1, and DESIGN-SYSTEM §7's census
   (`test_the_studios_stylesheet_holds_no_colour_literal_but_the_three_named`) stays green on the v2 copy.
3. **v1 4.7's "a long source line never pushes the foot" is restated with its bound**: true on every paper and scale
   in the brief; false at A6 200 % with a 330-char Compare source (A's crop: top strip whole, source whole, the bottom
   strip's FIRST text line shown, its second line cut, no slide). The sheet is still marked at the top. I tried no CSS
   to close it: any rule that lets the strips win must shrink the source line, which moves R-32's mutation anchors
   (`SHEET_ROWS` / `PRINT_WRAP`, `test_lodestar_progress_page.py:1702-1703`) and the source line's own wholeness rule.
   Ruled by the lead as a named bound (section 10, Q8), not built.
4. **More shipped sentences go false (A's (b))**: `lodestar_studio.py:1949-1950` ("Print makes a page for each
   slide", pinned word for word by `tests/lodestar/test_lodestar_deck_studio.py:191-195` `NEW_FINE`) and the palette
   label `lodestar_studio.js:798` ("Print every slide as PDF"), beside `lodestar/README.md:105-106`. R-97's rule applies:
   corrected IN this change, not at close-out.
5. **E-12's "printed sheets == K" has a scope**: it holds where the guard is lifted (Chromium 131+, scripting on). A
   guarded browser prints ONE sheet whatever K, by design. Named in the ADR and in the witnesses; E-12's pins (Letter,
   A4 in Chromium) do not move.
6. **The notice's one definition**: v1 defaulted to moving it into `htmlkit` (touching `chrome.py`). v2 defaults to a
   LODESTAR copy pinned word for word to `chrome._PRINT_GUARD_NOTICE` by a test — POLARIS's modules untouched by lane
   P (the build PR then carries no POLARIS product change for this lane). Lead's choice (Q4).

## 4. THE DESIGN, PRECISELY (prototype: `lanep/probes/P2/make_proto_v2.py`, applied and measured)

### 4.1 The deck's sheet is the page area (E-04-F1)
`src/schedule_forensics/web/static/lodestar_studio.css:523` — in `.ls-print-page{…}` replace `height:7.3in;` by
`height:100vh;box-sizing:border-box;overflow:hidden;` (the grid `auto minmax(0,1fr) auto`, the breaks, the ground:
unchanged — so R-32's anchors `SHEET_ROWS` and `PRINT_WRAP` stay). The comment `:518-519` is rewritten (the sheet is
the page area's height after the dialog's paper, margins and scale; no "7.3in fits both"). The K = 1 zone
(`:511`, `position:fixed;inset:0`) is not touched. No script change: `printPages()` (`lodestar_studio.js:740-767`)
already builds strip, host, source line, strip per slide and `paintMarks()` paints the strips.

### 4.2 No margin boxes in LODESTAR
No `@page` margin box, no named page. Every LODESTAR sheet carries its strips IN the flow (the deck's sheets, the
K = 1 zone, the guard sheet). Reasons, measured: section 1 (they vanish at None); v1 4.2 (at None they overprint the
top strip and garble its text layer: pdftotext 1 marking instead of 2); v1 4.4 (keyed on the bar's class, they go
stale after the in-page switch — `render()`, `lodestar_studio.js:238-244`, never sets the class). This AMENDS R-79
(lead ruling, Q2).

### 4.3 The guard (the operator's answer 1)
- **Detection, one rule for both programs**: LODESTAR serves POLARIS's `web/static/printguard.js` unchanged —
  `src/schedule_forensics/lodestar/server.py:201` `STATIC_ASSETS` gains `"printguard.js": "text/javascript;
  charset=utf-8"` (the archive takes it through `tools/lodestar/build_lodestar.py` `static_assets()`; 59 -> 60
  members, measured `wrote lodestar/LODESTAR.pyz (1,853,505 bytes, 60 members)`); the comment `server.py:195-199`
  ("none of Polaris²'s") says this one file is shared. FIRST script of `_HEAD` (`lodestar_shell.py:61-66`, before
  `lodestar_view.js`) and of the launch head (`lodestar_launch.py:160-161`). Class: `html.sf-print-marks`. Amends
  ADR-0543 (Q3).
- **Markup**: `lodestar_shell.print_guard(unclassified)` beside `mark_bar` (`:94-101`):
  `<div class=ls-print-guard data-no-i18n>` + bar + `<p class=ls-guard-notice>NOTICE</p>` +
  `<p class=ls-guard-empty>NOTHING</p>` + bar; each bar `<div class="ls-mark-bar ls-guard-mark" data-ls-mark
  style="background:{ground};color:{ink}">{marking text}</div>` (the colours from `_MARKING_COLOURS`, `:77`; the text
  server-rendered so a print with scripting off is marked; `data-ls-mark` so `render()` repaints it on an in-page
  switch — measured, P6). NO `cui-banner` class and NO `top`/`bottom` word on the guard's bars (so the frame's own
  regexes in `test_lodestar_launch.py:143-147, :155-158` still see exactly the frame's two). 5 elements, no id.
  Rendered by `frame()` right after `.ls-root` (`lodestar_shell.py:299`: `…{overlays()}</div>{print_guard(…)}{data}…`)
  and by `lodestar_launch_html()` after `.ls-root` (`lodestar_launch.py:217-218`; import `print_guard` at `:27-35`).
- **The words**: `PRINT_GUARD_NOTICE` = `chrome._PRINT_GUARD_NOTICE` word for word (`chrome.py:1329-1332`; the copy in
  `lodestar_shell.py`, a test holds them equal — Q4). `PRINT_NOTHING` = "Nothing on this page prints. Load a list or a
  schedule, then print its slides." (default words; the operator's to change at close-out — Q5).
- **CSS** (appended to `lodestar_studio.css` after `:528`; loaded by both studios and the launch page; TOKENS ONLY):
  ```
  .ls-print-guard,.ls-print-guard .ls-guard-empty{display:none}
  @media print{
    .ls-print-guard .ls-mark-bar{-webkit-print-color-adjust:exact;print-color-adjust:exact}
    .ls-print-guard .ls-guard-notice,.ls-print-guard .ls-guard-empty{margin:10mm 0;padding:4mm;
      font:700 12pt/1.4 var(--font-sans);text-align:center;color:var(--text-primary);
      background:var(--bg-panel);-webkit-print-color-adjust:exact;print-color-adjust:exact}
    html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}
    html:not(.sf-print-marks) body>.ls-print-guard{display:block!important;visibility:visible!important;
      position:static!important}
    html:not(.sf-print-marks) body>.ls-print-guard *{visibility:visible!important}
    html:not(.sf-print-marks):not(#ls-print-guard) body>*:not(.ls-print-guard){display:none!important}
    html:not(.sf-print-marks):not(#ls-print-guard) body>.ls-print-guard{display:block!important}
    @layer ls-print-guard{
      html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}
      html:not(.sf-print-marks) body>.ls-print-guard{display:block!important}
    }
    /* lifted, and nothing to print (the launch page, an empty studio): the guard's sheet with
       the "nothing prints" sentence in place of the notice */
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone)) .ls-root{display:none!important}
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard{
      display:block!important;visibility:visible!important}
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard *{
      visibility:visible!important}
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard .ls-guard-notice{display:none}
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard .ls-guard-empty{display:block}
  }
  ```
  The hide rule and the force rule are each held three ways (unlayered; the id-boosted unlayered copy; inside
  `@layer`), as R-70 / R-71 hold POLARIS's; the visibility force answers LODESTAR's own `body.ls-app *{visibility:
  hidden}` (`:509`).
- **The stopped page** (`lodestar_shell.py:359-371`): no script, two bars around a few lines; left unguarded
  (UNVERIFIED: a page listing many left-behind folders could reach a second sheet — folder names, not schedule
  content; Q9).

### 4.4 The sentences the guard makes false (R-97: in this change)
Default words (the operator's to change at close-out):
- `lodestar_studio.py:1949-1950`: "… Print makes a page for each slide in Microsoft Edge or Google Chrome (another
  browser prints one page that says it cannot mark every page); a PDF saved from the Print dialog cannot be restored."
  (prototyped; ruff clean — the file is E501-exempt, `pyproject.toml:206`).
- `lodestar_studio.js:798`: "Print every slide as PDF" -> "Print every slide (Edge or Chrome)".
- `lodestar/README.md:105-106`: "**Print** prints each slide on a sheet of its own, between its two marking strips,
  on any paper and at any scale in Microsoft Edge or Google Chrome; another browser prints ONE sheet with the marking
  and a note that it cannot mark every page." Plus a limits line: Margins / scale bound (Q8) and Firefox / Safari
  UNVERIFIED.
- `tests/lodestar/test_lodestar_progress_page.py:1661-1663` (docstring "a deck's sheet is 7.3 in high whatever the
  paper … there only the layout is held") and `:1731-1732` (the `under-the-foot` comment) become false; the
  `if k == 1 or paper != "A6"` exception (`:1696`) can be TIGHTENED to every paper (a deck now prints k sheets on A6 —
  A measured it: `A6 100/150/200 sheets 3 ok` for K = 3) — tightening, not weakening.

### 4.5 Each case, what prints (Chromium 158 measured; others as named)
| case | guard | prints |
| --- | --- | --- |
| Chromium 131+, scripting on, a deck K >= 2 | lifted | K sheets, each: strip, slide, source line, strip (any paper, margins, scale in the brief) |
| the same, K = 1 | lifted | 1 sheet (the fixed zone), strip, slide, source line, strip |
| the same, the launch page or an empty studio | lifted | 1 sheet: the guard's two bars and "Nothing on this page prints…" (today: ONE UNMARKED sheet, v1 4.5) |
| any browser without `Chromium` >= 131 in `userAgentData.brands` (Firefox, Safari, Chromium < 131) | on | 1 sheet: the session's marking, the notice, the marking — no slide, no source line, no task word; after the in-page switch the NEW marking (simulated) |
| scripting off (any browser) | on (no script, no class) | the same ONE sheet (Ctrl+P measured in Chromium) |
| the stopped page | none | its own two bars around its few lines (unchanged) |

## 5. THE NAMED BOUND
A6 (148 x 105 mm) at 200 % with a Compare whose two file names are 230 chars each (source 330 chars): 2 sheets ==
K, but the slide has no room, and the bottom strip's second text line is cut (A, `dlg/mx-proto3.log`; crop
`A/dlg/out-mx-proto3/a6-1.png`, looked at by me: top strip whole, the source whole, "CONTROLLED UNCLASSIFIED" of the
bottom strip shown). A6 is not offered by Save as PDF; A6 100 / 150 % and A5 / Statement at 200 % hold. The sheet is
marked (top whole, bottom partly). Recommendation: a README limit, not a build item (Q8). A 4 x 6 in card on a real
printer at 200 %: UNVERIFIED.

## 6. FILES OWNED, PER SUB-STAGE; ORACLE; RED-FIRST WITNESS

**The oracle (every witness)**: the PRINTED PDF, never the DOM alone — in CI by the repo's std-lib reader
(`tests/web/test_cui_marking_every_sheet_browser.py:126` `_Paper`: text runs, fills, alpha, the ground under a line;
CI installs no poppler) driven by `page.pdf()` at explicit paper sizes and scales; in the verifier's scratch ALSO by
pdftotext + a raster count of the strip's own colour (A's `strip_runs`) and the real dialog (`dlg/run_ls2.py`). The
marking strings come from `htmlkit.CUI_MARKING` / `UNCLASSIFIED_MARKING` (`htmlkit.py:22-23`), never typed.

### P1 — the sheet (E-04-F1, E-02-F1). Builder Opus high, own worktree; verifiers Fable, Fable (LAW 1).
Owns: `web/static/lodestar_studio.css:518-519,:523`; `lodestar/LODESTAR.pyz` (rebuilt); a NEW
`tests/lodestar/test_lodestar_print_sheets_browser.py`; `tests/lodestar/test_lodestar_progress_page.py:1661-1663,
:1696, :1731-1732` (text + the A6 tightening).
Witnesses (red on `c664873d`, green after):
1. K = 2 and K = 3 on A5, Executive, B5, Statement landscape (explicit sizes) and Letter 120 / 130 %, A4 110 %, Letter
   106-110 %, A4 103 % (E-04 v2's "one strip lost" band): sheets == K; every sheet two marking texts, two strip bands,
   ONE source line. Red today: `[1,0,1,0,1,0,1]` (v1 section 2; A `out-mx-today1`: 20 of 24 BAD).
2. The same on an UNCLASSIFIED session, on Compare (`compare-143`), in the four views — regression guards.
3. K = 1 every paper / scale above — green before and after (guard of the untouched zone).
4. Letter / A4 at 100 %: every recovered part equal to today's (E-12's pins unchanged).
5. **E-02-F1 (R-89)**: each printed strip READ on the paper by `_Paper`: the marking text present as text, at its
   set size, its ink >= 4.5:1 on the ground AS PRINTED with backgrounds OFF (`print_background=False`; the strip keeps
   its ground only by `print-color-adjust:exact`). Today's values: `#fff` on `#502b85` 10.37:1, on `#007a33` 5.48:1.
Mutants red BY NAME (the names are the builder's to word): `height:7.3in` restored (1 red: on A5, sheets != K and sheets with no marking);
`print-color-adjust` removed from `.ls-print-page .ls-print-mark` (5 red: "white ink on white paper"); strip ink ==
ground; a 1 px strip font (E-02's N6a-d).

### P2 — the guard. Same builder, after P1 is carried in; verifiers Fable, Fable.
Owns: `web/static/lodestar_studio.css` (the guard block after `:528`); `web/lodestar_shell.py:61-66, :94-101 (new
print_guard + the two constants beside it), :299`; `web/lodestar_launch.py:27-35, :160-161, :217-218`;
`lodestar/server.py:195-215`; `web/lodestar_studio.py:1949-1950`; `web/static/lodestar_studio.js:798`;
`lodestar/LODESTAR.pyz`; the pins of section 7; a NEW `tests/lodestar/test_lodestar_print_guard_browser.py`.
Witnesses (red today: the deck prints K sheets, the launch page an UNMARKED sheet):
6. Simulated non-Chromium (`delete Navigator.prototype.userAgentData` before any script — ADR-0566's method): the
   deck K = 3, Compare, K = 1, the empty studio, the launch page -> ONE sheet: first and last line the marking, the
   notice between, no task word, no source line; CUI and UNCLASSIFIED; after the in-page switch the NEW marking.
7. Scripting off (Chromium, `java_script_enabled=False`): the studio and the launch page print the guard sheet.
8. Lifted Chromium, nothing to print (launch, empty studio, empty Compare): ONE sheet, the marking twice, the "nothing
   prints" sentence once, no notice. Today: 1 sheet, no marking (A `t-launch.log`: `mk [0] strips [0]`).
9. The guard's notice legible: `_Paper` ink >= 4.5:1 on its ground, backgrounds off and on, four views.
10. `lodestar_shell.PRINT_GUARD_NOTICE == chrome._PRINT_GUARD_NOTICE` (if Q4 = copy).
11. `/static/printguard.js` served 200 from LODESTAR and byte-identical to `src/…/static/printguard.js` (add to
    `test_lodestar_server.py:1426-1446` `_STATIC_PROBES`; the "none of Polaris²'s" 404s stay).
Mutants red BY NAME (ADR-0566's set, aimed at LODESTAR): the hide rule removed ("prints 3 sheets, not one"); its
id-boosted copy and its layer copy removed one at a time under a page rule that forces a body child; the visibility
force removed ("the sheet holds no marking"); the guard's bars without `data-ls-mark` (the switched marking stale on
the guard sheet); `printguard.js` not loaded (Chromium prints the guard sheet — witness 4 red); the threshold
`>= 130` and `>= 0` (A's `pg_mut.js`).

### P3 — docs. Sonnet under the anti-weakening check.
The lane's ADR (next free number on the build branch); README `:105-106` + the limits lines; the hygiene docstring
`test_lodestar_page_hygiene.py:202-203` (the meta is the opt-out Chromium honours; `translate="no"` alone did not stop
the offer in A's control); HANDOFF / SESSION-LOG / LESSONS per the repo.

**The real dialog (scratch only; CI has no display)**: the verifier re-runs `dlg/run_ls2.py` on the built archive —
Default / None / Minimum, Letter / A4 / A5, 100 / 130 % — and treats "Print preview failed." as the known harness flake
(1 of my 9 LODESTAR dialog runs, `v2-k3` A5 None, re-run and held in `v2-k3r`; never read as a result).

## 7. THE PINS THAT MOVE, BY NAME (measured on the v2 copy; each passes on `wt/OP`: `9 passed`, A's `2 passed`)
Non-browser (`t-nb-v2.log`: `9 failed, 893 passed in 213.52s`):
1. `tests/lodestar/test_lodestar_deck_studio.py::test_a_fitting_list_is_the_old_studio_plus_three_keys` — `NEW_FINE`
   (`:191-195`) follows the studio's sentence (4.4). Digest untouched (the test maps NEW_FINE back to H_FINE).
2. `tests/lodestar/test_lodestar_launch.py::test_the_compliance_chrome_and_the_drawer_are_the_frames_own` — `:141`
   `page.count(CUI_MARKING) == 2` -> 4, and `:154` (`UNCLASSIFIED_MARKING`) -> 4: the guard's two bars carry the text
   (needed: scripting off). The two `re.findall` asserts (`:143-147`, `:155-158`) do NOT move.
3. `tests/lodestar/test_lodestar_launch.py::test_every_asset_the_page_loads_is_served_from_the_package_and_nothing_remote`
   — `_LAUNCH_ASSETS` (`:66-73`) += `/static/printguard.js`.
4-7. `tests/lodestar/test_lodestar_server.py::test_every_asset_the_pages_load_is_served_and_there_is_no_ai[/onepager-empty,
   /onepager-loaded, /onepager-compare-empty, /onepager-compare-loaded]` — `_STUDIO_SCRIPTS` (`:477-481`) gains
   `/static/printguard.js` FIRST.
8. `tests/lodestar/test_lodestar_pyz.py::test_the_archive_holds_exactly_59_members_adr_0539_0541_0543_0544_0545_and_lodestar_2_5`
   (`:590`) — `MEMBERS` (`:514`) += `schedule_forensics/web/static/printguard.js`; the test's NAME says 59 (a rename to
   60 is a visible move; the lead says whether the name changes).
9. `tests/lodestar/test_lodestar_pyz.py::test_ls08_a_crlf_checkout_builds_the_identical_archive` (`:638`) — moves with
   `MEMBERS` (`48 == 59 - 12` printed), no edit of its own.
Browser (`t-b-v2.log`: `2 failed, 83 passed`):
10-11. `tests/lodestar/test_lodestar_deck_browser.py::test_one_slide_has_no_pager_and_the_old_dom[/onepager]` and
   `[/onepager-compare]` — `H_CENSUS` (`:40-43`): `594 -> 599`, `878 -> 883` (the guard's 5 elements); ids (92, 99),
   their sha (`769628da7e5ba64a`, `ccbc287568f5ab48`) and the slide counts unchanged — printed.
Did NOT move on v2 (A's list had it): `test_lodestar_page_hygiene.py::test_the_studios_stylesheet_holds_no_colour_literal_but_the_three_named`
(tokens). Held on v2: the R-32 tests `-k "source_line_longer or source_line_cut"` `20 passed` (the `under-the-foot`
mutant still named); `test_lodestar_launch_browser.py`, `test_lodestar_page_hygiene_browser.py` (its `BOXES` census),
`test_lodestar_frame_browser.py` inside the `83 passed`. The rest of the LODESTAR browser modules: see section 9.

## 8. WHAT STAYS UNVERIFIED
A physical printer (Minimum = hardware margins, P11; 4 x 6 in cards); Chrome / Edge stable, Firefox, Safari (P12; the
guard's lift / keep there is ADR-0566's documentation plus the simulation; `print-color-adjust`, `@layer`, `:has` in
their print); why the kiosk route's Minimum equals None; a pointer click on the dialog's options (select `change`
events only); a SCHEDULE's deck (MSPDI / .mpp) printed; the stopped page with many folders; the translate offer in
Edge and on the launch / stopped pages; Executive / B5 / Statement through the dialog (page.pdf only).

## 9. THE REST OF THE CENSUS (written last)
`t-b2-v2.log`, on the v2 copy: `test_lodestar_studio_browser.py`, `test_lodestar_page_space_browser.py`,
`test_lodestar_schedule_page_browser.py`, `test_lodestar_schedule_card_browser.py`, `test_lodestar_glyph_table_browser.py`,
`test_lodestar_progress_browser.py`, `test_lodestar_progress_page.py` (whole), `test_lodestar_schedule_page.py` ->
**`1017 passed in 727.80s`**. So every LODESTAR test module but one was run on v2: 9 + 2 move (section 7), the rest
pass. NOT run: `tests/lodestar/test_lodestar_py310.py` (the 3.10 interpreter run; my batteries did start the v2
archive under Python 3.10 — `run_ls2.py` uses `cpython-3.10` — and it served every page) and POLARIS's suites (no
POLARIS file changes in v2; A ran POLARIS's four print modules on its copy: `207 passed`).

## 10. RULINGS THE LEAD MUST MAKE (yes / no, my default in brackets)
1. **LAW 1 on `main` (POLARIS), first**: at Chromium's real print dialog "Margins: None", sheets 2..n-1 of every
   multi-sheet POLARIS page print with NO marking (three drivers, two routes; through the kiosk route "Minimum" too).
   Open it as its own POLARIS item from `main` (own design and PR, not lane P, not #738), and reopen E-01's HOLD on
   ADR-0565 :132-133? [YES]. (Measured input for that design: `position:fixed` print bars repeat on every sheet at
   None but cover content rows — section 1, side probe.)
2. Amend R-79: LODESTAR marks every physical sheet by page-high in-flow sheets (`100vh`), NOT by margin boxes? [YES]
3. LODESTAR serves POLARIS's `printguard.js` unchanged (amends ADR-0543's "none of Polaris²'s" for this one file)?
   [YES]
4. The notice as a LODESTAR copy pinned equal to `chrome._PRINT_GUARD_NOTICE` (POLARIS untouched), rather than moved
   into `htmlkit`? [YES]
5. The launch page's and an empty studio's print becomes the two bars and "Nothing on this page prints. Load a list or
   a schedule, then print its slides." (today: one UNMARKED sheet)? [YES — words the operator's at close-out]
6. The three shipped sentences (studio `:1949-1950`, palette `:798`, README `:105-106`) are corrected in P2 with the
   default words of 4.4? [YES]
7. The 11 pins of section 7 move with a lead note each, and the pyz test's NAME changes 59 -> 60? [YES; YES]
8. A6 at 200 % with a 330-char Compare source (bottom strip's second line cut, top whole) is a README limit, not a
   build item? [YES]
9. The stopped page stays unguarded? [YES]
10. E-12's "printed sheets == K" is scoped in the ADR to a lifted guard (a guarded browser prints one sheet)? [YES]
11. Answer 4 (translate) needs no markup change and no CI witness (the measured opt-out is already on every page;
    headed-only)? [YES]
12. R-98's flags do not silence a full Chromium's calls to www.google.com (7 refused in my kiosk run): add more
    flags to the probe rule? [the lead's; outside lane P]

## 11. FOR THE OPERATOR (plain words)
- "When POLARIS prints a long page and you pick Margins: None in Chrome's print box, the CUI marking is missing from
  every page but the first and the last. We will fix POLARIS so the marking prints at any margin. Until then: please
  print POLARIS with Margins left at Default." (Information, and an interim instruction the lead may choose to send.)
- "Do you ever print LODESTAR slides on very small paper — postcard or 4 x 6 inch cards — at 200 % size? On that
  paper the bottom marking strip can be cut. Yes or no?"
