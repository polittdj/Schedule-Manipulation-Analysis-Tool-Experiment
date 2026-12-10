# DESIGN-P — lane P (print): every physical sheet LODESTAR prints carries the session's marking

Measurer and designer: lane P subagent (A181's fix round). Tree: `wt/OP` at `c664873d` (read-only, untouched).
Probes: `lanep/probes/P/` (feas/ = method, dlg/ = the batteries). Written as I went; the final sections are at the end.

## 0. Method — the REAL print dialog, driven (not `page.pdf()`)

- Full Chromium `/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` ("Google Chrome for Testing 158.0.8127.88"), HEADED
  under `xvfb-run -a -s "-screen 0 1400x1000x24"`, `--no-sandbox`, launched by Playwright (no `--kiosk-printing`).
  `navigator.userAgentData.brands` = `[Not.A/Brand 24, Chromium 158]` (printguard lifts: `html.sf-print-marks` true).
- The page calls `window.print()`. The dialog opens as a CDP target `page chrome://print/` (seen with `Target.getTargets`).
  I attach (`Target.attachToTarget`, flatten false; messages by `Target.sendMessageToTarget`) and set the dialog's OWN
  settings model (`print-preview-app` → shadowRoot `#model`, `setSetting`): `mediaSize` = the option object taken from
  the Save-as-PDF destination's own `capabilities.printer.media_size.option` list; `scalingType` (CUSTOM is **4** in this
  build — measured: values 0..5 tried, only 4 makes `createPrintTicket().scaleFactor` follow `scaling`) + `scaling`;
  `margins` 0 Default / 1 None / 2 Minimum / 3 Custom + `customMargins` (pt, re-applied after the preview regenerates).
  The ticket (`createPrintTicket`) is read back at Save time and logged per run (`at_save`).
- The dialog's own **Save** button is clicked (`print-preview-button-strip` → `.action-button`, text "Save"); the native
  GTK "Save File" chooser opens (screenshot `feas/chooser.png`) and is accepted with Return through XTEST (ctypes on
  `libXtst.so.6`, `dlg/xkey.py`). The PDF lands in `$HOME/Downloads`. **No `page.pdf()` anywhere in these batteries.**
- What this is NOT: a click on the dialog's `<select>` elements (the model's `setSetting` is what those selects call —
  UNVERIFIED that every UI path is identical); a physical printer (Minimum on a real printer = its hardware margins);
  "Save as PDF" offers Legal / Letter / Tabloid / A0..A5 only — **no Executive, B5 or Statement** (read from its
  capability list), so the short paper measured is **A5**.
- `--kiosk-printing` (E-01's probe4 route) was tried first: it does print through the dialog's pipeline with sticky
  settings, and margins were honoured, but **scaling was NOT** (100 % and 200 % gave identical PDFs: the sticky value
  E-01 would have typed, `scalingType: 3`, is not CUSTOM in this build) — so kiosk was dropped for the batteries.
  E-01's probe4 itself failed ("NO PDF written") because `chrome_kwargs()` resolves the HEADLESS SHELL
  (`HeadlessChrome 158` in its brands): no dialog exists there.
- Readers: `pdftotext -layout` (marking count per sheet), `pdftotext -bbox` (each marking line's box; letter-spaced
  text arrives one letter per word, so a line is matched by walking its words in x order), `pdftoppm` raster:
  (a) `ink_clear` = dark pixels inside the marking's box outside every other word's box, (b) `hit` = share of a clean
  print's glyph pixels (template from the Default run, sheet 2) dark at the same place, (c) for LODESTAR strips, bands
  of the strip's own colour (#502b85) per sheet (E-04 v2's raster), plus the source line and task words per sheet.
  Every "invisible" verdict was also looked at as a crop (files named below).

## 1. MEASURED — POLARIS on `main`'s mechanism (ADR-0565 margin boxes), the REAL dialog

`/help` (session: `timeline-005-dense+long-tasks`), Letter 100 % unless named. Log `dlg/pol.log`, `dlg/pol2.log`.

| Margins | sheets | marking per sheet (pdftotext) | VISIBLE (raster) |
| --- | --- | --- | --- |
| Default | 32 | 2 margin lines every sheet (+ bars on 1 and 32) | top AND bottom on 32 of 32 (hit 1.0, ink 857 each) |
| **None** | 23 | the TOP margin text is in the PDF at y = -3.2 pt (cut by the sheet's edge); NO bottom line on any sheet | **sheets 2..22: NO visible marking** (hit 0.00-0.01; ink_clear 0 on 2-3, only table rules elsewhere); sheet 1 shows only the in-flow top bar, sheet 23 only the in-flow bottom bar. Crops: `out-pol-t/s2m1-02-top.png`, `s3m1-top.png`, `s5m1-top.png`, `s3m1-bot.png` — the page's own content (a panel, a table header) is painted OVER the margin text |
| Minimum (Save as PDF) | 24 | top at y -1.0, bottom at 777.5 of 792 | top and bottom on 24 of 24, glyph tops slightly cut (crop `dlg/m2top.png`, `m2bot.png`) |
| Custom 18 pt | 22 | top 1.3, bottom 775.3 | top and bottom on 22 of 22 (ink_clear 857 = the clean print's) |

**LAW 1 FINDING ON `main` (POLARIS):** with Chromium's real print dialog set to **Margins: None**, every sheet of a
multi-sheet POLARIS page between the first and the last prints with NO visible marking — ADR-0565's margin boxes are
reduced to a zero-height top box whose text the page content covers, and the bottom box is not drawn at all.
ADR-0565 :132-133 left exactly this UNVERIFIED ("the real dialog's None"). `printguard.js` lifts the guard (Chromium
158), so ADR-0566 does not catch it. The suite's reader (`test_cui_marking_every_sheet_browser._faults`) would flag the
missing bottom band, but no test prints at Margins None through the dialog (`page.pdf(margin=0)` keeps the CSS
`@page` margin — ADR-0565's own note).

Second battery (`dlg/pol2.log`), the same reader, templates from the matching Default run:

| Page, paper, scale | Default | None |
| --- | --- | --- |
| `/help` A5 100 % | 48 sheets, every sheet top + bottom visible | 40 sheets, **sheets 2..40 no visible margin marking** (39 also no visible top) |
| `/help` Letter 130 % | 43 sheets, every sheet top + bottom | 38 sheets, **sheets 2..37 no visible marking** |
| `/onepager` (POLARIS² deck, #738, `op-print-page{height:100vh}` + in-flow strips, named page `opslide`) Letter 100 % | 2 sheets, 2 markings + 1 source line each | **2 sheets, 2 markings + 1 source line each** |
| `/onepager` A5 130 % | 2 sheets, 2 + 1 each | **2 sheets, 2 + 1 each** |

So: margin boxes FAIL at None at every paper and scale tried; a page-high sheet carrying its strips IN THE FLOW holds at
None, on short paper and scaled — measured on POLARIS²'s own deck in the same build (its `opslide` named page has no
margin-box content, so those sheets are marked by their in-flow strips alone).

## 2. MEASURED — today's LODESTAR deck (K = 3, `timeline-107`, the shipped `LODESTAR.pyz` under Python 3.10), REAL dialog

Log `dlg/ls-today.log`. Strips = raster bands of #502b85; text = marking count (pdftotext); source = the source line.

| Paper, scale | Margins | sheets (K = 3) | strips / sheet | marking text / sheet | source / sheet | slide sheets with NO marking |
| --- | --- | --- | --- | --- | --- | --- |
| Letter 100 % | Default, None, Custom 18 pt | 3 | [2, 2, 2] | [2, 2, 2] | [1, 1, 1] | — |
| A5 100 % | Default, None, Minimum | **7** | [1, 0, 1, 0, 1, 0, 1] | [1, 0, 1, 0, 1, 0, 1] | [0, 0, 1, 0, 1, 0, 1] | **2, 4, 6** |
| Letter 130 % | Default, None | **7** | the same | the same | the same | **2, 4, 6** |
| A4 110 % | Default | **7** | the same | the same | the same | **2, 4, 6** |

**E-04-F1 is CONFIRMED through the real dialog** (both verifiers used `page.pdf`): margins do not rescue it — at None the
A5 sheet's short side (5.83 in) is still under 7.3 in. The cause stands as named: `lodestar_studio.css:523`
`.ls-print-page{height:7.3in;…}` (the comment at :518-519 "7.3in fits both" is true of Letter and A4 at 100 % only).

## 3. THE TWO PRINT PATHS (read, then printed)

### POLARIS (`main`, merged into this build)
- `web/static/base.css:237` `@page{margin:14mm}` (in the screen-to-print block); `:250-272` ADR-0565's block: `@page`
  margin boxes `@top-center` / `@bottom-center` (bold 8 pt, black), the named pages `@page cui` / `@page unclassified`
  holding the two strings, chosen by `:root:has(>body>.cui-banner.cui){page:cui}` (and the twin); the bars print their
  own ground (`print-color-adjust:exact`), jarvis's `body::after` off the paper.
- `base.css:283-307` ADR-0566's guard: `.sf-print-guard{display:none}`; under print with `html:not(.sf-print-marks)`
  every `body>*` but the bars and the notice hidden (unlayered 0,3,2; the id-boosted unlayered copy 1,3,2; the same
  inside `@layer sf-print-guard`), the bars and the notice FORCED (`display:block!important`, unlayered 1,2,2 + layer).
- `web/static/printguard.js:1-35` (first script in both heads: `chrome.py:68`, `launch.py:168`): `Chromium` brand at
  version >= 131 in `navigator.userAgentData.brands` sets `html.sf-print-marks`; everything else leaves the guard on.
- `chrome.py:1329-1343` `_PRINT_GUARD_NOTICE` + `_print_guard_html(state)` (i18n, `data-no-i18n`).
- Printed: Default margins hold everywhere measured; **None loses every sheet's visible marking but the first and the
  last** (section 1). POLARIS²'s deck (#738, `app.css:1337-1348`: `.op-print-page{page:opslide;height:100vh;
  box-sizing:border-box}` + in-flow strips + a source line) holds at None, A5 and 130 % (section 1).

### LODESTAR (this build)
- Pages: `lodestar_shell.frame()` (`lodestar_shell.py:271-300`: `<html lang="en" translate="no">`, `NO_TRANSLATE`
  meta, `_HEAD` = `lodestar_view.js` FIRST then `lodestar_tokens.css`, `lodestar_studio.css`; body `ls-app`; the two
  bars `mark_bar()` (`:94-101`, `class="ls-mark-bar cui-banner {cls} {where}" data-ls-mark`, inline colours) are
  children of `.ls-root`, NOT of `body`); the launch page `lodestar_launch.lodestar_launch_html()`
  (`lodestar_launch.py:157-219`, the same head shape + `lodestar_launch.js/.css`, body `ls-app ls-launch`, bars inside
  `.ls-root`); the stopped page `lodestar_shell.py:359-371` (no script, inline `<style>`, `cui-banner` bars, one sheet).
- Print CSS: `lodestar_studio.css:497-528`. `@page{size:landscape;margin:.4in}` (:502). Under print every
  `body.ls-app *` is `visibility:hidden` (:509) and only `.ls-print-zone` (K = 1: the slide box itself,
  `lodestar_studio.py:1052-1056`: strip, `#lsSlide`, strip; `position:fixed;inset:0`, a grid auto/1fr/auto, :511) or
  `#lsPrintPages` (K >= 2, :521-527) is shown. The deck sheet `.ls-print-page{height:7.3in;…;break-after:page;
  break-inside:avoid}` (:523) — THE defect site.
- Script: `lodestar_studio.js:709-769`. `printSlide()` (the Print button) paints the marks, `printPages()`, then
  `window.print()`; `beforeprint` -> `printPages()` (Ctrl+P too), `afterprint` -> `noPrintPages()`. `printPages()`
  builds `#lsPrintPages` (a BODY child) with one `.ls-print-page` per slide: strip `.ls-mark-bar.ls-print-mark`, host,
  `.ls-print-source` (the state's `source`, R-32), strip; adds `body.ls-paged`; `paintMarks()` (:353-358) paints every
  `.ls-print-mark` from `S.marking` (text + inline colours — NO class). K = 1: the source line is inserted into the zone.
- The in-page marking switch: `/marking` form -> `act("marking")` (:467), no reload; `render()` (:238-244) repaints
  every `[data-ls-mark]` bar's TEXT and INLINE COLOURS only — **the server-rendered class `cui` / `unclassified` on the
  bars is never updated** (read; witness in section 4.4).
- No slide (the empty studio, `has_slide` false at `lodestar_studio.py:1050`): no `.ls-print-zone` exists, so every
  element is hidden in print (E-04 v1 N2: "the empty studio prints a blank sheet"). The launch page: `body.ls-app`
  too (measured in section 4.5).
- Archive: `tools/lodestar/build_lodestar.py:41-87` MODULES (htmlkit, lodestar_shell/studio/launch, server, …) and
  `static_assets()` (:92-105) = `lodestar/server.py:201-215` `STATIC_ASSETS` (7 LODESTAR files + icon + fonts). It
  carries **none** of POLARIS's print files: no `base.css`, no `printguard.js`, no `chrome.py` (ADR-0543: "none of
  Polaris²'s"). CSP (`web/security.py:26-30`): `script-src 'self'` (no inline script), `style-src 'self'
  'unsafe-inline'` (inline `style=` allowed — the bars already use it).
- Translate (answer 4): ALREADY in the markup since stage C (`07399267`): `translate="no"` on `<html>` and
  `<meta name="google" content="notranslate">` on the studio pages (`lodestar_shell.py:52-59, 287-288`), the launch
  page (`lodestar_launch.py:157-158`) and the stopped page (`:359-360`); pinned by
  `tests/lodestar/test_lodestar_page_hygiene.py:202-209`. E-03 left its BEHAVIOUR UNVERIFIED (LAW1-057) — section 4.6.

## 4. THE DESIGN (the smallest change; every part measured or marked UNVERIFIED)

### 4.1 What replaces the fixed-height sheet
`lodestar_studio.css:523` `.ls-print-page{height:7.3in;…}` -> `height:100vh;box-sizing:border-box;overflow:hidden`
(the grid `auto minmax(0,1fr) auto`, the breaks and the ground unchanged). In Chromium's print, `100vh` is the page
area's height — after the dialog's margins and its scale — so ONE slide fills ONE physical sheet whatever the paper,
the margins or the scale, and its two strips and its source line are in the flow of that sheet. This is exactly the
shape POLARIS²'s deck already ships in this build (`app.css:1342-1343`), measured holding through the real dialog at
None, A5 and 130 % (section 1). The comment at :518-519 ("7.3in fits both") is rewritten.

### 4.2 The in-flow strips STAY, and LODESTAR gets NO margin boxes (a LEAD RULING: R-79 named the margin boxes)
- A slide is also a picture (PDF export, screenshot): its strips travel with it; they are the only marking that is
  in the content area, so the only one that survives Margins: None (section 1: margin boxes fail at None on every
  paper and scale tried; POLARIS²'s in-flow strips hold).
- Measured on the prototype WITH margin boxes (`dlg/proto.css`, served onto `lodestar_studio.css` by a route; K = 3,
  `dlg/ls-proto.log`): at Default every sheet carries 4 markings (2 black margin lines + 2 strips); at **None the
  top margin box overprints the top strip** — visually hidden under the strip's ground (crop
  `out-ls-proto/p1top.png`) but the PDF's TEXT layer is garbled ("COONNTTRROOLLLLEEDD UUNN…"): pdftotext finds ONE
  marking per sheet instead of two. Margin boxes would make LODESTAR's own text-layer checks (and any reader) worse
  exactly where they add nothing.
- Margin boxes need the marking text as a SECOND copy in CSS chosen by the bar's class, and LODESTAR's in-page
  switch never updates that class (section 3) — a margin line saying CUI over Unclassified strips (witness 4.4).
- Every sheet LODESTAR prints is BOUNDED (the K = 1 zone is `position:fixed;inset:0`; the deck's sheets are page-high;
  the guard sheet and the empty sheet below are single short blocks): no LODESTAR content flows past a sheet, so the
  in-flow strips reach every physical sheet without margin boxes.
- A sheet with BOTH (if the lead keeps the margin boxes anyway): over-marking at Default (4 lines), a garbled top
  text layer at None/custom-small, and the class must be kept in step by `render()`.

### 4.3 The guard (the operator's answer 1): a browser that cannot be shown to mark every sheet prints ONE marked sheet
- **Detection — ONE rule for both programs:** serve POLARIS's own `web/static/printguard.js` from LODESTAR too
  (`lodestar/server.py:201` `STATIC_ASSETS` + `"printguard.js": "text/javascript; charset=utf-8"`; the archive takes it
  through `build_lodestar.static_assets()` with no list of its own to edit), as the FIRST script of `_HEAD`
  (`lodestar_shell.py:61`, before `lodestar_view.js`) and of the launch head (`lodestar_launch.py:161`). This amends
  ADR-0543's "none of Polaris²'s files" for this one file (a LEAD RULING; the alternative — the same 12 lines inside
  `lodestar_view.js` — keeps ADR-0543 but makes two copies of a LAW 1 rule that E-01's teeth (E-01-F1, -F2) then
  have to hold twice). Class set: `html.sf-print-marks` (the same name: the guard CSS below keys on it).
- **Markup — the guard carries its OWN two bars:** `lodestar_shell.print_guard(unclassified)` -> a BODY child
  `<div class=ls-print-guard data-no-i18n>` = bar + `<p class=ls-guard-notice>` + bar; each bar
  `class="ls-mark-bar ls-guard-mark" data-ls-mark style="background:…;color:…"` (so `render()` repaints it on an in-page
  switch exactly as it repaints the two frame bars). Rendered by `frame()` (after `.ls-root`, before the JSON blocks)
  and by `lodestar_launch_html()` (after `.ls-root`). Its own bars, because LODESTAR's bars are `.ls-root` children
  and LODESTAR's print CSS hides `body.ls-app *` by visibility: ONE body child to show, no exception list to keep in
  step with the frame. The notice: the English sentence of `chrome._PRINT_GUARD_NOTICE` (`chrome.py:1329-1332`);
  LODESTAR has no i18n. ONE definition: move the English constant to `htmlkit` (a member of both) and import it in
  `chrome.py` (no behaviour change on POLARIS) — or, if the lead keeps `chrome.py` out of #738, a LODESTAR copy pinned
  word for word to it by a test.
- **CSS (in `lodestar_studio.css`, loaded by both studio pages and the launch page):** `.ls-print-guard{display:none}`
  in every medium; under `@media print` with `html:not(.sf-print-marks)`: every `body>*` but the guard
  `display:none!important`, held three ways as R-70 / R-71 hold POLARIS's (unlayered; an id-boosted unlayered copy
  `:not(#ls-print-guard)`; the same inside `@layer ls-print-guard`); the guard `display:block!important`,
  `visibility:visible!important` on it and every descendant (LODESTAR's own `body.ls-app *{visibility:hidden}`,
  :509), its bars `print-color-adjust:exact`, the notice black on its own white (ADR-0566's 2.6:1 lesson).
  Prototype: `dlg/guard.css`.
- **The stopped page** (`lodestar_shell.py:359`) has no script and prints its two bars around a few lines: left
  unguarded (UNVERIFIED: a stopped page listing many left-behind folders could reach a second sheet — folder names, not
  schedule content).

### 4.1/4.2 measured — the prototype `100vh` + margin boxes (`dlg/proto.css`), K = 3, the REAL dialog (`dlg/ls-proto.log`)

| Paper, scale, margins | sheets | strips (raster) | marking text (pdftotext) | source | bare |
| --- | --- | --- | --- | --- | --- |
| Letter 100 Default / A5 100 Default / A5 100 Minimum / Letter 130 Default / A4 110 Default / Letter custom 18 pt | 3 | [2,2,2] | [4,4,4] | [1,1,1] | — |
| Letter 100 **None** / A5 100 **None** | 3 | [2,2,2] | **[1,1,1]** (top text layer garbled by the overprint) | [1,1,1] | — |
| Letter 130 **None** | 3 | [2,2,2] | **[3,3,3]** | [1,1,1] | — |

Today's A5 / 130 % / A4 110 % "7 sheets, 2-4-6 bare" become 3 sheets == K, two strips and one line each. The
`100vh`-only shape (no margin boxes, the recommendation) is measured below (4.7).

## 5. FILES, TESTS, WITNESSES, ORACLE, SUB-STAGES

### 5.1 Every file to change (path:line)
1. `src/schedule_forensics/web/static/lodestar_studio.css:518-519` (the comment) and `:523` (`height:7.3in` ->
   `height:100vh;box-sizing:border-box;overflow:hidden`); new guard rules after `:528` (4.3; `dlg/guard.css` is the
   prototype).
2. `src/schedule_forensics/web/lodestar_shell.py:61-66` `_HEAD` (printguard.js FIRST); `:271-300` `frame()` (the guard
   after `.ls-root`); a new `print_guard(unclassified)` beside `mark_bar` (`:94-101`).
3. `src/schedule_forensics/web/lodestar_launch.py:160-161` (printguard.js first) and `:217-218` (the guard after
   `.ls-root`).
4. `src/schedule_forensics/lodestar/server.py:201-215` `STATIC_ASSETS` += `printguard.js` (and its comment :195-199,
   ADR-0543's "none of Polaris²'s").
5. `src/schedule_forensics/web/htmlkit.py:22-23` neighbourhood: `PRINT_GUARD_NOTICE` (English) — and
   `src/schedule_forensics/web/chrome.py:1329-1332` imports it (no POLARIS behaviour change) — OR a pinned copy in
   `lodestar_shell.py` (lead's choice, 4.3).
6. `src/schedule_forensics/web/static/lodestar_studio.js` — ONLY if the empty studio's sheet (4.5) needs the script; the
   design keeps it CSS-only. (`render()` :238-244 already repaints every `[data-ls-mark]`, the guard's bars included.)
7. `lodestar/LODESTAR.pyz` rebuilt (`python tools/lodestar/build_lodestar.py`; `--check`); `lodestar/README.md:105-106`
   (E-04 v2: "false there") rewritten for paper and scale; ADR + HANDOFF + SESSION-LOG + LESSONS per the repo.
8. NOT changed: `base.css`, `printguard.js` (served as it is), POLARIS's pages — UNLESS the lead rules the POLARIS
   None finding into this lane (section 1; it is `main`'s, not LODESTAR's).

### 5.2 Tests and pins that MOVE, by name (each a lead note under ADR-0564's anti-weakening rule)
- `tests/lodestar/test_lodestar_deck_browser.py::test_one_slide_has_no_pager_and_the_old_dom[/onepager]` and
  `[/onepager-compare]` — `H_CENSUS` (:40-43) counts every `body *` element outside the slide: the guard adds 4
  elements to each (594 -> 598, 878 -> 882 if the guard has no id; the id list and its sha are unchanged only if it
  has none). Re-derived by the builder, not typed from here (UNVERIFIED count).
- `tests/lodestar/test_lodestar_server.py` `_STUDIO_SCRIPTS` (:477-481) and the test that reads it,
  `test_every_asset_the_pages_load_is_served_and_there_is_no_ai` — `/static/printguard.js` first.
- `tests/lodestar/test_lodestar_launch.py:68` (the launch page's script list) — the same.
- `tests/lodestar/test_lodestar_pyz.py:573` (the member list) and `:686-697` (allowlist == archive) — one member more;
  the byte-identity test needs the rebuild.
- `tests/lodestar/test_lodestar_progress_page.py::test_a_source_line_longer_than_one_line_of_type_is_whole_on_every_sheet`
  (:1646; its docstring :1661 "a deck's sheet is 7.3 in high whatever the paper" becomes false; its `NEEDS` table of
  which paper wraps the line is paper-dependent through the sheet's height) and
  `test_mutation_a_source_line_cut_on_its_sheet_is_named[under-the-foot]` (:1730-1738 types "a slide that takes 7.3 in of
  a sheet … 7.3 in (a deck's sheet) high": on a page-high sheet the mutant must be re-derived so it still pushes the line
  off the foot, or it stops measuring).
- `tests/lodestar/test_lodestar_deck_browser.py::test_print_gives_every_page_its_own_marked_sheet` (:426) — unchanged
  asserts (Letter, A4 == K); EXTENDED, not edited, by the new witnesses below.
- Possibly `tests/lodestar/test_lodestar_page_hygiene.py` (`BOXES`, :39 — the text-box census by state): the notice is
  `display:none` on screen; whether the census counts it is UNVERIFIED (read the census before the build).
- `tests/web/test_onepager_deck_render.py::test_the_studio_with_no_slide_prints_no_data_word` (:754) — still true if the
  empty studio prints a marked sheet; re-run.

### 5.3 Red-first witnesses (each RED on `c664873d`, GREEN on the build) — the oracle is the PRINTED PDF
Read per sheet by the repo's std-lib reader (ADR-0565's `_Paper`; CI has no poppler) AND, in the verifier's own scratch,
by pdftotext + a raster count of the strip's own colour (E-04 v2's `bands()`), never the DOM alone:
1. **Short paper:** a deck K = 2 and K = 3 printed on A5 landscape (and Executive by explicit size — `page.pdf` takes any
   size; the real dialog has no Executive) — sheets == K; every sheet two strips (text AND colour band) and ONE source
   line. Red today: `[1,0,1,0,1,0,1]`, sheets 2-4-6 bare (section 2).
2. **Scaled:** Letter 130 %, A4 110 % (and Letter 106-110 % / A4 103 %, E-04 v2's "one strip lost" band) — the same.
3. **K = 1:** unchanged (the fixed zone) — one sheet, two strips, one line, every paper/scale above (a regression
   guard, green before and after).
4. **Both markings:** an UNCLASSIFIED session, K = 3, A5 and 130 %: every sheet two Unclassified strips, no CUI text.
5. **Four views:** dark / bright / contrast / console x K = 3 x A5: the same counts (tokens print Bright in every view —
   `lodestar_tokens.css:641` — so this is a regression guard).
6. **Compare:** a pair whose deck is K >= 2 (E-04 v2's compare-143) on A5 and 130 %: the same.
7. **Non-Chromium (simulated: `delete Navigator.prototype.userAgentData` before any script, ADR-0566's method):** the
   deck, the empty studio and the launch page each print ONE sheet: first and last line the session's marking, the
   notice between, no task word, no source line — CUI and UNCLASSIFIED; and after an in-page switch, the NEW marking.
   Red today: the deck prints K sheets (it has no guard).
8. **Scripting off (Chromium):** the studio and the launch page print the guard sheet (Ctrl+P: no page script runs).
9. **Chromium unchanged where it was right:** Letter / A4 at 100 % print the same sheets, strips and line as today
   (every recovered part equal, ADR-0566's "lifted" twin).
10. **Mutation twins, red by name:** `height:7.3in` restored (witnesses 1-2 red by sheet); the guard's hide rule removed
    (7 red: "prints K sheets, not one"); the guard's bars without `print-color-adjust` / without `data-ls-mark` (the
    switched marking stale on the guard sheet); printguard.js not loaded (Chromium prints the guard sheet — witness 9
    red); the guard's visibility force removed (LODESTAR's own `visibility:hidden` blanks the sheet: "no marking").
11. **The REAL dialog (scratch, not CI — CI has no display):** the verifier re-runs `dlg/run_lodestar.py` (protovh /
    the built tree) at Default / None / Minimum / Custom, Letter / A5, 100 / 130 %.

### 5.4 Sub-stages (ADR-0564; LAW 1: Fable first AND second verifier)
- **P1 (one builder, Opus high, its own worktree):** 4.1 (+ the source-line test re-derivation) — the E-04-F1 fix
  alone, smallest diff, witnesses 1-6, 9, 10 (first). Verify: Fable (first), Fable (second).
- **P2 (the same builder, after P1 is carried in):** 4.3 the guard (+ printguard.js served, the notice's one
  definition, the empty studio / launch page sheet per 4.5, the census pins) — witnesses 7, 8, 10 (rest). Verify:
  Fable, Fable.
- **P3 (docs, Sonnet under the anti-weakening check):** README :105-106, ADR, the H census re-derivation notes.
- **NOT lane P unless the lead rules it in:** POLARIS's None finding (section 1) — a `main` defect, its own design.

### 4.4 MEASURED — margin boxes keyed on the bar's class go STALE after the in-page switch (`dlg/g-chromium.log`)
Prototype `proto.css` (+ `guard.css`), Chromium (guard lifted), the deck K = 3, then the studio's OWN `/marking` form
submitted in the page (`act("marking")`, no reload). After it: `LSStudio.state().marking.cls` = `unclassified`; the frame
bars read `class="ls-mark-bar cui-banner cui top"` with the text "Unclassified • no CUI controls asserted". Printed
through the real dialog (Letter, Default): **3 sheets, each with 2 CUI lines (the margin boxes) AND 2 Unclassified
strips** — two contradictory markings on every sheet. Any margin-box design must make `render()` (`lodestar_studio.js
:238-244`) set the bar's class too; the recommended design (no margin boxes) has no second copy to go stale.

### 4.5 The launch page and the empty studio — today they print ONE UNMARKED sheet (`dlg/g-today.log`)
Today (no prototype), the real dialog, Letter: `/launch` and the empty `/onepager` each print **one sheet with no
marking** — at Default only Chrome's own header/footer (date, "Launch — LODESTAR", the URL, "1/1"), at None nothing
(`out-g/today-chromium-launch-Letter-100-m0.pdf`). Both pages are `body.ls-app`, so `lodestar_studio.css:509` hides
everything and there is no print zone. Nothing of a schedule is on the sheet, but it is a printed sheet with no
marking. DESIGN: where the guard is lifted and the page has nothing to print
(`body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))`), the print shows the guard's own sheet with ONE other
sentence ("Nothing on this page prints. Load a list or a schedule, then print its slides.") in place of the browser
notice — two bars and a sentence, ONE sheet. CSS only (`:has` — Chromium 105+; outside Chromium the guard rule
already applies). Prototype `dlg/guard_empty.css`; measured in 4.8.

### 4.6 Translate (the operator's answer 4) — see 4.9 for the measurement
The opt-outs are ALREADY in every page LODESTAR serves (section 3) and pinned as markup. What answer 4 still owes is
their BEHAVIOUR, which E-03 left UNVERIFIED: measured in 4.9 (headed Chromium, `chrome://translate-internals`'s own
log, and the omnibox). No markup change is designed unless that measurement refutes the opt-outs.

### 4.7 "Sheets == K" (E-12's pin: headline K == PPTX slides == pager pages == printed sheets)
Today a slide on short paper or scaled spills: its top strip alone on one sheet, the slide bare on the next, the line
and the bottom strip on the third (sheets 2K + 1 = 7 for K = 3). Under 4.1 a sheet IS the page area and
`overflow:hidden` + `break-inside:avoid` keep each slide on one sheet: sheets == K on every paper, margin and scale
measured (4.1/4.2 table; the `100vh`-only shape below). A long source line takes rows from the slide (`minmax(0,1fr)`),
it never pushes the foot (the R-32 long-name test re-derived, 5.2). The witnesses type `sheets == K` PER PAPER AND
SCALE, so the pin is held where it broke.

### 4.8 / 4.9 — measured last (appended below as they return)

## 6. PREMISES, each with the probe that would refute it
| # | Premise | Refuting probe | Status |
| --- | --- | --- | --- |
| P1 | In Chromium's print, `100vh` is the page area after the dialog's margins AND scale, so one sheet = one slide | the real dialog, K = 3 (and K = 2), Default / None / Minimum / Custom 18 / Custom 4 pt x Letter / A5 / A4 x 100 / 110 / 130 / 160 %: any sheets != K, a sheet with < 2 strips or != 1 source line | MEASURED (4.1/4.2 + 4.8) |
| P2 | Margin boxes do NOT mark at Margins: None in the real dialog | POLARIS /help through the dialog, raster of each sheet's top/bottom | MEASURED: they vanish (section 1) |
| P3 | Every LODESTAR print is bounded (nothing flows past a sheet), so in-flow strips reach every sheet without margin boxes | print EVERY LODESTAR route and state (launch, empty studio, K = 1, K >= 2, Compare K = 1 / >= 2, a schedule's deck, the data drawer and the history open, the tour running) at A5 130 % None: any sheet count above the expected | PARTLY measured (launch, empty, K = 3, K = 2); Compare, schedule decks, drawer/history/tour states UNVERIFIED |
| P4 | A margin box keyed on the bar's class goes stale on the in-page switch | 4.4 | MEASURED (stale on 3 of 3 sheets) |
| P5 | printguard.js's brand rule is right for LODESTAR as for POLARIS (Chromium >= 131 lifts; anything else keeps) | ADR-0566's 5 brand lists + E-01's 19 (node) on the served file | inherited from ADR-0566 / E-01 (same file, unchanged): re-run by the verifier |
| P6 | The guard sheet in a non-Chromium browser is ONE sheet: marking first and last, the notice, no content; after an in-page switch the NEW marking | `delete Navigator.prototype.userAgentData` (simulation) + the real dialog | MEASURED in simulation (4.8); a REAL Firefox / Safari UNVERIFIED |
| P7 | Scripting off: Ctrl+P prints the guard sheet | Chromium `java_script_enabled=False`, Ctrl+P into the real dialog | 4.8 |
| P8 | `translate="no"` / the Google meta stop Chrome's offer | 4.9 | 4.9 |
| P9 | The census pins move only by the guard's elements | the builder re-derives `H_CENSUS` on the built tree and diffs the element list | UNVERIFIED |
| P10 | `:has()` (the named page selector, the empty sheet's selector) is honoured in print in Chromium | the empty-sheet run (4.8) | 4.8 |
| P11 | A real printer's "Minimum" margins behave like a small custom margin | no printer here | UNVERIFIED (Custom 18 pt held on POLARIS and LODESTAR; Custom 9 / 4 pt below) |
| P12 | Chrome / Edge stable behave as Chrome for Testing 158 | no such binary here | UNVERIFIED |

Also from `dlg/g-chromium.log`: the same switched deck on A5 at **None**: per sheet CUI lines 0, Unclassified lines 1
(pdftotext) — the stale CUI margin text and the Unclassified strip overprint each other in the text layer.

## 7. WHAT STAYS UNVERIFIED ON THIS MACHINE
- A physical printer (its "Minimum" = hardware margins; its driver's own scaling / fit-to-page); the dialog's
  "Fit to printable area" / "Fit to paper" scaling types (only Default and Custom were driven).
- Executive, B5, Statement through the dialog (Save as PDF offers none); they are covered by `page.pdf` sizes in the
  witnesses and by A5 (shorter than all of them) through the dialog.
- Firefox, Safari, Edge, Chrome stable (no binary): the guard's lift/keep in them is ADR-0566's documentation plus the
  simulation; `@layer` / `:has` / `print-color-adjust` in Firefox and Safari; `100vh` in their print (irrelevant while
  the guard keeps them to one sheet).
- That setting the dialog's model (`setSetting`) is identical to clicking its `<select>`s (the selects call it).
- Chrome's own header/footer (the dialog's default "Headers and footers" ON) was in force in every Default run of
  these batteries (seen on the launch page's sheet); it was not toggled.
- The census pins' new counts (P9); Compare, schedule decks and the drawer / history / tour states under the design (P3).

### 5.3 (continued)
12. **E-02-F1 (R-89: lane P's):** the printed strips — the deck's, the K = 1 zone's and the guard's — are READ on the
    paper: the marking text present as text, set at its size, its ink at 4.5:1 or more on the ground AS PRINTED with
    backgrounds OFF (the dialog's default; `print-color-adjust:exact` is what keeps the purple ground), by ADR-0565's
    reader (`_Paper`: fills, alpha, the ground under the line). Mutants red by name: `print-color-adjust` removed
    (white ink on white paper), ink == ground, a 1 px font (E-02's N6a-d, which passed 73 tests each).

### 4.8a MEASURED — the RECOMMENDED shape: `100vh` only, no margin boxes (`dlg/proto_vh.css`), K = 3, the REAL dialog (`dlg/ls-vh.log`)

| Paper, scale, margins | sheets | strips (raster) | marking text | source | bare |
| --- | --- | --- | --- | --- | --- |
| Letter 100 Default, Letter 100 **None**, A5 100 Default, A5 100 **None**, A5 100 Minimum, Letter 130 **None**, A4 110 Default, **A4 160 None**, Letter Custom 18 pt, **Letter Custom 4 pt** | **3 == K** in all 10 | [2,2,2] | [2,2,2] (clean text layer) | [1,1,1] | — |

Every run: R-32 holds (two strips read as text AND as colour bands, one source line, sheets == K). Against today's
7 sheets with 2-4-6 bare on A5 / 130 % / A4 110 %.

### 4.8b MEASURED — the guard and the "nothing prints" sheet, prototype `proto_vh.css` + `guard.css` + `guard_empty.css`, the REAL dialog (`dlg/g2-*.log`)
- Chromium (guard lifted): `/launch` Letter None -> 1 sheet: the marking first and last, the "Nothing on this page
  prints…" sentence between, nothing else (today: an UNMARKED sheet). Empty `/onepager` A5 130 % None -> the same.
  The deck K = 3 on A5 None -> 3 sheets, 2 strips + 1 source line each (the guard does not touch Chromium's deck).
- Simulated non-Chromium (`delete Navigator.prototype.userAgentData`): the deck K = 3, **after the in-page switch to
  Unclassified**, A5 None -> **1 sheet: "Unclassified • no CUI controls asserted" twice, the notice once, no CUI text,
  no source line, no task word** (the guard's bars follow the switch through `data-ls-mark`). `/launch` -> 1 sheet,
  2 markings + the notice (+ Chrome's own header/footer at Default). Earlier (`g-nonchromium.log`, with margin boxes):
  `/launch`, empty `/onepager`, the deck K = 3 -> 1 sheet each, marking first and last, notice 1, task words 0
  (raster `out-g/gs-1.png`).
- K = 2 (`timeline-233`, `dlg/ls-vh-k2.log`): A5 None and Letter 130 % Default -> 2 sheets == K, [2,2] strips,
  [1,1] source.

### 4.9 MEASURED — Chrome's translate offer (`xlate/`, headed Chromium 158, `chrome://translate-internals` open)
Four Spanish pages (`lang="es"`, 25 Spanish sentences) under an English browser (`--lang=en-US`); the omnibox and the
page read off the X display (`xlate/grid.png`):
| page | the translate icon in the omnibox | the "Spanish / English" offer bubble |
| --- | --- | --- |
| no opt-out | YES | YES |
| `translate="no"` on `<html>` ONLY | **YES** | **YES** — the standard attribute alone does NOT stop Chrome's offer |
| `<meta name="google" content="notranslate">` only | no | no |
| both (what LODESTAR serves) | no | no |
LODESTAR's own pages with and without the two opt-outs under `--lang=es`: no offer either way — `--lang` did not change
the target language here (the Spanish control page was still offered "Spanish / English"), so that negative control
could not fail: UNVERIFIED for LODESTAR's English pages under a non-English Chrome. What IS shown: the opt-out that
works in Chromium 158 is the Google meta, and every LODESTAR page carries it (`lodestar_shell.py:59, 288, 360`,
`lodestar_launch.py:158`). DESIGN: no markup change; the hygiene test's docstring (`test_lodestar_page_hygiene.py:202-203`
"the web's standard opt-out") should say the meta is the one Chromium honours, and a browser witness is owed only where
a headed Chromium runs (not CI). Seen in passing: Chrome shows a "Reading mode" chip on the studio pages (another
browser feature over the page's text; not measured, a note for the lead). POLARIS's pages carry neither opt-out (grep of
`chrome.py`, `launch.py`): outside lane P.

### 4.8c MEASURED — the rest (the REAL dialog)
- **K = 1** (`timeline-001`, 20 rows; `dlg/k1.log`, prototype `100vh` — the K = 1 zone is not touched by it): A5 None
  and Letter 130 % None -> 1 sheet, 2 strips, 2 marking texts, 1 source line.
- **Scripting off** (Chromium, `java_script_enabled=False`, the dialog opened by a REAL Ctrl+P on the X display through
  XTEST — no page script; `dlg/ns.log`): `/launch` Letter Default and the empty `/onepager` A5 None -> 1 sheet each: the
  marking twice, the notice once, no content (fail closed, as ADR-0566 on POLARIS).
- **POLARIS custom margins** (`dlg/pol3.log`, `/help` Letter): Custom 9 pt -> 23 sheets, top and bottom marking on
  every sheet (glyph tops cut at the edge, as at Minimum); **Custom 4 pt -> sheets 2..22 NO visible marking, no bottom
  line on any of 23** — the same failure as None. The margin-box marking needs roughly 9 pt of page margin; a real
  printer's "Minimum" (its hardware margins, often 3-6 mm = 8.5-17 pt) is on that edge: UNVERIFIED.

## 8. WHAT THE LEAD RULES (the return's `lead_ruling_needed`)
1. **LAW 1 on `main` (POLARIS), first:** Chromium's real print dialog at Margins **None** (or Custom <= 4 pt) prints every
   sheet of a multi-sheet POLARIS page between the first and the last with NO visible marking; ADR-0565 :132-133's
   UNVERIFIED line is REFUTED. The guard does not catch it (Chromium lifts it). Not lane P's to fix (POLARIS pages flow;
   no CSS forces a page margin under "None"); its own design / ruling, and whether E-01's HOLD is reopened.
2. **R-79's "margin boxes" for LODESTAR:** this design recommends NONE (4.2, 4.4: they vanish at None, garble the strip's
   text layer there, and go stale on the in-page switch); every LODESTAR sheet is page-high and carries its strips in
   the flow (4.8a: 10 of 10 margin / paper / scale cases, + K = 1, K = 2). R-79 must be amended to say so, or the
   builder adds the margin boxes AND makes `render()` keep the bar's class.
3. **ADR-0543:** LODESTAR serves POLARIS's `printguard.js` (one rule, recommended) vs. a copy in `lodestar_view.js`.
4. **The notice's one definition:** `htmlkit.PRINT_GUARD_NOTICE` (touches `chrome.py`, no POLARIS behaviour change) vs. a
   pinned LODESTAR copy.
5. **New wording (beyond E-04-F1):** the launch page's and the empty studio's printed sheet — today ONE UNMARKED sheet —
   becomes the two bars and "Nothing on this page prints. Load a list or a schedule, then print its slides." (the lead
   or the operator owns the sentence).
6. Answer 4 needs no markup change (the meta that Chromium honours is already on every page); the lead decides whether a
   headed-only browser witness is owed.
