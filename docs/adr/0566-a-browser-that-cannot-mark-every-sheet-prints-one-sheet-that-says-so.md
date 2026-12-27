# ADR-0566 — A browser that cannot mark every printed sheet prints ONE sheet that says so

**Status:** Accepted · **Date:** 2026-12-09 · **Extends:** ADR-0565 (every printed sheet carries the
marking), ADR-0426 (one derivation of the marking) · **Ruling:** R-69 (Law 1; the operator's "1. Y")

## Context

ADR-0565 marks sheets 2..n-1 of a printed POLARIS page by drawing the marking in `@page` margin boxes, a
Chromium feature. Its own LIMIT (the lead's ruling 8; a Codex review's P1 on #756): a browser that does not
paint margin boxes prints the two in-flow `.cui-banner` bars on the FIRST and LAST sheet only, the sheets
between them unmarked — and `launcher.py` opens the OS default browser (`webbrowser.open`), which need not
be Chromium. The operator ruled (R-69): in such a browser a print of ANY POLARIS page is ONE sheet — the
session's marking top and bottom and a notice to print from Edge or Chrome, in the session's language —
and nothing of the page's content; fail closed; Chromium's print unchanged; the screen unchanged.

## The plan, attacked (QC-3) — every assumption run on the unchanged tree `59ca3053`

| Assumption | Verdict |
| --- | --- |
| `navigator.userAgentData.brands` shows Chromium here | **SURVIVED** — on the served app (`http://127.0.0.1`, a secure context: `isSecureContext` true, which `userAgentData` needs): headless shell `[Chromium 158, Not.A/Brand 24, HeadlessChrome 158]`; full Chromium headless and HEADED (Xvfb) `[Not.A/Brand 24, Chromium 158]` |
| an init script can simulate a browser without it | **SURVIVED** — `delete Navigator.prototype.userAgentData` before any page script: `'userAgentData' in navigator` false in all three builds |
| `@media print` can hide every body child but the two bars and a notice, ONE sheet | **SURVIVED** — forced on in Chromium (CSS appended to the served `base.css`, the notice inserted): `/help`, no-slide `/onepager`, `/analysis/TP5`, `/`, `/launch`; console and jarvis; Letter and A4 — every print ONE sheet: margin marking, top bar, notice, bottom bar, margin marking; no content word |
| every POLARIS page loads its scripts in `chrome._LAYOUT`'s head or `launch.py`'s | **SURVIVED** — the only two documents that load `base.css`; LODESTAR's pages load neither (`lodestar_shell`, `lodestar_launch`); `exhibits/report_html.py` is a CLI file with no marking and no server route |
| no test pins `theme.js` as the FIRST script | **SURVIVED** — the pins are relative (`gantt.js` < `chartframe.js` < `<main>`, the loader tag, presence); #756's module needs `@page cui` and `body::after` to stay in ONE rule each, so the guard is its own block |
| the notice can be in the session's language with scripting off | **SURVIVED** — `i18n.translate(text, lang)` server-side; `translate.js` reads the language from the per-render boot JSON (a switch reloads), and `data-no-i18n` keeps it from sending the notice to the AI fallback |
| a class on `<html>` is safe | **SURVIVED** — no static script assigns `documentElement.className` |
| the notice can inherit the print block's `body{color:#000}` | **FELL** (measured on the built tree) — the boot screen's own grey ink: the notice printed at **2.6:1**. The notice now carries its own black on white |
| two prints of one page are identical | **FELL** — the sysmon HUD (fixed, every sheet, `/api/system` polled every 2 s) changes CPU/RAM text between prints; the comparison answers every poll with one response |
| Firefox / Safari have no `userAgentData`, Edge / Chrome list `Chromium`, margin boxes arrived in Chromium 131 | **UNVERIFIED** here (no Firefox, Safari, Edge or Chrome binary). Each failure direction is closed: a browser without the brand prints the notice |

## Decision

1. **`static/printguard.js`**, the FIRST script in both heads, synchronous: a `Chromium` entry at version
   **131 or later** (margin boxes, ADR-0565) in `navigator.userAgentData.brands` sets `html.sf-print-marks`;
   anything else — no `userAgentData`, no `Chromium` brand, an older Chromium, an exception, scripting off,
   the file not loaded — leaves the guard on. It reads nothing of the page and sends nothing.
2. **`base.css`**, a block after ADR-0565's: `.sf-print-guard{display:none}` (every medium), and under
   `@media print` with `html:not(.sf-print-marks)`: every `body>*` but the two bars and the notice
   `display:none!important`; the notice `display:block!important`, bold 12 pt, centred, `color:#000` on its
   own `background:#fff` (`print-color-adjust: exact`) — as the print block above sets the body, legible on
   every theme's ground and on the boot screen's.
3. **`chrome._print_guard_html(state)`** — the ONE rendering of the notice (`_PRINT_GUARD_NOTICE`, an i18n
   key with es / fr / de / pt), `lang` and `data-no-i18n` on it, right before the bottom bar in `_LAYOUT` and
   in the boot screen; re-exported from `web.app` (the monolith contract).

The version floor (131) is stricter than "Chromium-based": an older Chromium does not paint margin boxes,
so it prints the notice too (fail closed). **The cost of failing closed:** Chromium with scripting OFF prints
the notice, not the page (measured: `/help` one sheet).

## Verification

`tests/web/test_print_guard_non_chromium_browser.py` (40 tests; CI's browser census) prints with Chromium and
reads the paper with ADR-0565's std-lib reader. Guard on (the simulated browser): ONE sheet; the content area's
first and last line the page's own bar text; between them the notice and nothing else; the margin bands only
the marking; bars and notice at 4.5:1 or more as printed — `/help` and the no-slide One-Pager, Letter and A4;
`/launch` and `/`, backgrounds off and on; UNCLASSIFIED; Spanish (the notice in Spanish, the bars standard);
four themes x backgrounds off and on; scripting off in Chromium. The brand decision on five lists (Edge 158 and
Chrome 131 lift; Chromium 130, no `Chromium` brand, no brands keep). Guard lifted (Chromium): the page printed,
the change taken out of it in place (its two rules, the notice, the class), printed again — every line, size,
alpha, fill, glyph run and painted shape of every sheet equal, `/help` and the One-Pager, Letter and A4. The
screen: every element's box and computed style with the change and without it, one synchronous step, four
themes x Chromium / not.

- **Green:** 40 passed under the default fonts and 40 passed under CI's font set. ADR-0565's module, whole:
  30 passed under each.
- **Red on `59ca3053`** (the module run against a `git archive` of it): **36 failed, 4 passed** — by name
  `prints 21 sheets, not one` + `no notice on any sheet` (`/help`, every theme, UNCLASSIFIED, scripting off),
  6 / 5 sheets (the One-Pager), the boot screen `no notice on the sheet` + its content, Edge / Chrome not
  lifted, the strip finding 0 rules. The 4 passes are the cases whose truth the old tree shares (Chromium 130,
  no `Chromium` brand, no brands: not lifted; the lifts-everywhere twin: every sheet, no notice).
- **Twins, red by name, in the suite:** the guard never set — the script lifting it everywhere, and the CSS
  guard removed (each: `prints n sheets, not one`, `no notice on any sheet`, n from the PDF); the guard set in
  Chromium too (the script never lifts: `prints 1 sheets; without the guard the page prints n`); the notice
  without the marking (`no marking bar at the top / bottom of the sheet`); the guard as `@media all` (the
  screen). The legibility check went red first on the built tree (the boot screen, 2.6:1). In scratch, `printguard.js` served
  through a route with no version floor, a floor of 132, any brand, or `/Chrom/` matching: each red on its brand case.
- **An independent oracle** (scratch): the SAME session served by `59ca3053` and by this tree, each printed by
  Chromium as served — `/help`, no-slide `/onepager`, `/analysis/TP5`, `/`, `/settings`, `/launch`; console and
  jarvis; Letter and A4: **20 of 24 papers identical** in every recovered part. The 4 others are `/` sheet 1,
  text identical, one accent shape's extent differing by ~3 pt — and two `59ca3053` servers differ the same
  way (an animated shape): noise, not this change.

## Consequences

- In a browser not shown to be Chromium 131+, every print of a POLARIS page is ONE sheet that says to print
  from Edge or Chrome: never content without the marking on a sheet. The screen is unchanged there too.
- Chromium (Edge, Chrome) prints exactly as before. With scripting off it prints the notice (fail closed).
- v1.0.318 (#748 / #751 / #753 claim 1.0.314-316; #756 took 1.0.317); the wheel and the nine installers
  rebuilt. LODESTAR untouched (no member changed; `build_lodestar.py --check` current).

## Deliberately NOT done

- No print in Firefox, Safari, Edge or Chrome was run: the brand lists and the absence of margin boxes there are
  documentation, not measurements (UNVERIFIED); the simulation deletes `userAgentData` in Chromium.
- A browser that spoofs a `Chromium` brand without painting margin boxes would lift the guard; nothing in a page
  can tell it apart.
- Polaris²'s One-Pager slide sheets live on #738, not on `main`: out of scope. The exhibit report
  (`exhibits/report_html.py`, a CLI file with no marking) is not a served page.
- `tests/web/test_r10_performance_contract.py::test_panelkit_click_drives_a_performance_tile[jarvis]` fails here
  on this tree AND on `59ca3053` (`[20, 19]`): pre-existing, not touched.

## Amended 2026-12-09 (R-70) — the guard FORCES the bars and the notice

**The defect.** The guard left the two `body>.cui-banner` bars out of its own hide rule but never forced them
displayed, so a page's own print CSS could still hide them. A verifier found it on a TRIAL merge of this pull
request with #738 (the LODESTAR 2.5 build, not on `main`), whose One-Pager deck adds
`@media print{body.op-paged>:not(.op-print-pages){display:none!important}}` (`app.css`, specificity 0,2,1): in
the simulated browser the deck (K = 1, 2, 3 slides) printed ONE sheet holding the notice ALONE — both bars
computed `display:none`. A browser without margin boxes would print that sheet with no marking at all. On
`main` no page's print CSS hides the bars (the lead's census of every shipped `.css` and inline `<style>`), so
the defect was latent on `main` and live with #738. The lead ruled (R-70): fix it at the source, in the guard,
for the CLASS — a page print rule that hides the body's children, the bars included.

**The plan, attacked (QC-3).**

| Assumption | Verdict |
| --- | --- |
| the class is observable on `main`'s own pages | **SURVIVED** — on `d54ec39e`, a print stylesheet added to the page (adopted, after every page stylesheet) of each shape: `/help`, `/launch`, `/onepager` x Letter, A4 — **18 of 18** red by name: `no marking bar at the top of the sheet`, `no marking bar at the bottom of the sheet` (shapes `body>*` 0,0,1 and `body.X>:not(.Y)` 0,2,1), plus `no notice on the sheet` (a shape out-ranking the guard's selectors, 2,3,1) |
| an `!important` declaration in a cascade layer beats an unlayered `!important` one of any specificity | **SURVIVED** in Chromium 158 — with the unlayered force taken out, the layer alone holds against all three shapes |
| an id in `:not()` lets an unlayered rule out-rank any class-only page rule | **SURVIVED as first written — on evidence that could not refute it; corrected by R-72.** The check recorded here (the layer taken out; `body>*` 0,0,1 and `body.X>:not(.Y)` 0,2,1 held) would have passed WITHOUT the id: both shapes are below the id-less rule (0,2,2). The check that does test the id is the shape `classes-out-rank-the-force` (`:root:not(.sf-a):not(.sf-b) body.sf-hostile>:not(.sf-hostile-keep)`, 0,5,1): with `@layer` stripped, the rule WITH the id (1,2,2) prints one clean sheet (`[]`); with the id taken out (the verifier's mutant `force-unlayered-no-id`, whose suite had no product assert red) it prints no top bar, no bottom bar and no notice. Measured; a page selector with two ids still beats the rule (red by name) |
| the fix closes #738's live case | **SURVIVED** — the trial merge (`f965d5e8`, read-only) with this `base.css` served into the page: the deck K = 1, 2, 3, the bars computed `block`, ONE sheet, `_guard_faults` `[]` on each; Chromium as served: 1 / 2 / 3 sheets, every recovered part identical with and without the fix |
| the screen and Chromium's print are untouched | **SURVIVED** — every new rule is inside the one `@media print` block and keyed on `html:not(.sf-print-marks)`; the module's screen and Chromium-unchanged tests pass unchanged |
| `@layer` is parsed by Firefox and Safari | **UNVERIFIED** here (no such browser): documentation only. The unlayered rule is kept for a browser that drops the block |

**The fix** (`base.css`, inside ADR-0566's `@media print` block only): an unlayered rule
`html:not(.sf-print-marks):not(#sf-print-guard) body>.cui-banner` / `…body>.sf-print-guard{display:block!important}`
(1,2,2), and the same two selectors (without the id) `{display:block!important}` inside `@layer sf-print-guard`.
The bars are `<div>`s with no `display` set anywhere: `block` is their own display. `printguard.js`, the screen and
Chromium's print with the guard lifted are unchanged.

**Tests** (`tests/web/test_print_guard_non_chromium_browser.py`, 40 -> 66; no existing assert changed):
the class test — three hostile shapes x `/help`, `/launch`, `/onepager` x Letter, A4, under the simulated browser,
`_guard_faults` `[]` (18); the unlayered rule alone against the two class-only shapes (2); the layer alone against all
three (3); mutation twins red by name (3) — both force rules removed (`body>*`, `body.X>:not(.Y)`: the two bar
faults) and the layer removed (the shape that out-ranks the guard: the two bar faults and `no notice on the sheet`).
The existing twin "the notice without the marking" now removes the force rules with the exclusion: measured, the old
mutant on the fixed `base.css` printed a clean sheet (`[]`) — it would have stopped measuring anything.

- **Red:** the class test on `d54ec39e`'s `base.css` (a scratch worktree, this module copied in): 18 failed of 18, by
  the names above.
- **Green:** the module 66 passed (83.9 s), twice — on this tree and on a scratch worktree with this diff applied
  (default fonts; CI's font set not re-run here).

**A converse case, not in R-70** (measured, latent): a page print rule that FORCES a body child
displayed out-ranks the guard's hide rule (0,3,2 — measured below; first written here as 0,2,2) when its
specificity is higher — `:root:not(#sf-a) body>main{display:block!important}` printed `/help` as 21 sheets;
`body>main{display:block!important}` did not. No shipped stylesheet loaded by a POLARIS page carries such a rule
(`main` and #738's `app.css`, by grep: `.op-print-pages` sets no `display`). Left to the lead, who ruled it closed in
this pull request (R-71, below).

## Amended 2026-12-09 (R-71) — the guard's HIDE rule is held the same two ways

**The ruling.** R-71 (b): close the converse now, by R-70's mechanism — the hide rule gets an id-boosted unlayered
copy and the same hide rule inside `@layer sf-print-guard`. Outside the class, disclosed and NOT fixed: a page that
takes the bars off by `visibility`, `opacity`, an inline `style="…!important"`, or an `!important` rule in a page
cascade layer declared before `sf-print-guard` (no `@layer` exists in `src/` apart from the guard's).

**The plan, attacked (QC-3).**

| Assumption | Verdict |
| --- | --- |
| the converse is observable on `main`'s own pages, every page and format | **SURVIVED** — on the R-70 tree (before any R-71 edit), a force-show print stylesheet added to the page (adopted, after every page stylesheet) under the simulated browser, `/help`, `/launch`, `/onepager` x Letter, A4: **12 of 24 red by name** — the class-only shape that out-ranks the hide rule without an id (`:root:not(.sf-a):not(.sf-b):not(.sf-c) body>:not(.sf-print-guard):not(.cui-banner)`, 0,6,1) and the two-id shape (`:root:not(#sf-a):not(#sf-b) body>main`, `…body>details`, 2,1,2): `/help` `prints 21 sheets, not one`, `/onepager` `prints 2 sheets, not one`, `/launch` `the sheet holds more than the notice: HANDLING&EXPORT-CONTROLNOTICE…` (the text normalized), with faults naming its grey lines illegible (2.6:1, 2.7:1) |
| the class-only shapes below the hide rule are already held | **SURVIVED** — `body>main,body>details` (0,0,2) and `body>:not(.sf-print-guard):not(.cui-banner)` (0,2,1): the other 12 green on the R-70 tree |
| the hide rule is 0,2,2 (as written in R-70) | **FELL** — measured on the R-70 `base.css`: a force-show at 0,3,1 (`body.X>:not(.sf-print-guard):not(.cui-banner)`) printed one clean sheet; the same at 0,3,2 (`html body.X>…`, a tie, declared later) printed 21 sheets. The hide rule is **0,3,2** |
| each force-show rule is in effect, not silently unapplied | **SURVIVED** — every case first measures, under print media, with the guard lifted for one synchronous step over a non-important control sheet that hides every body child, that the rule changes the computed `display` of at least one body child; the check fails closed (an early version of it measured 0 for every shape — `adoptedStyleSheets` is a live array, copied by reference — and failed, it did not pass) |
| the layer alone holds against every shape; the id copy alone against every class-only shape | **SURVIVED** — measured in Chromium 158 (tests below) |
| the screen and Chromium's print are untouched; the module's census of two top-level `sf-print` rules stays true | **SURVIVED** — both new rules are inside the one `@media print` block, keyed on `html:not(.sf-print-marks)`; the screen and Chromium-unchanged tests pass unchanged |
| `@layer` is parsed by Firefox and Safari | **UNVERIFIED** here (no such browser), as in R-70; in a browser that drops the block, a force-show with two ids still beats the id copy (measured: the twin below) |

**The fix** (`base.css`, inside ADR-0566's `@media print` block only):
`html:not(.sf-print-marks):not(#sf-print-guard) body>*:not(.cui-banner):not(.sf-print-guard){display:none!important}`
(1,3,2), unlayered, and the hide rule itself as the first rule of the existing `@layer sf-print-guard` block (beside
R-70's force rules: the hide rule names neither the bars nor the notice, so the two never meet). `printguard.js`, the
screen and Chromium's print with the guard lifted are unchanged.

**Tests** (the module 66 -> 102): the class test — four force-show shapes x `/help`, `/launch`, `/onepager` x Letter,
A4, `_guard_faults` `[]` (24); the id copy alone, `@layer` stripped, against the three class-only shapes (3); the
layered hide alone, the id copy removed, against all four (4); mutation twins (5) — **the layered hide removed**: the
two-id shape `prints 21 sheets, not one` (the 0,6,1 class-only shape stays one clean sheet: the id copy holds it);
**`@layer` stripped AND the id copy removed** (the hide rule as before R-71): the 0,6,1 class-only shape and the two-id
shape each `prints 21 sheets, not one` (`body>:not(.sf-print-guard):not(.cui-banner)`, 0,2,1, stays one clean sheet:
the old hide rule holds it). The twin's red assert, run on the unmutated `base.css`, fails (`1` sheet) — it can fail.
The twin "the notice without the marking" takes the bars' exclusion out of all three hide rules now; its locator pin
was re-derived 1 -> 3 (dated in the helper), its assert on the faults unchanged.

- **Red:** the class test on the R-70 tree: 12 failed, 12 passed (by the names above).
- **Green:** the module 102 passed (118.2 s, default fonts; CI's font set not re-run here).

## Amended 2026-12-09 (R-72) — the id in the unlayered force rule is measured; the One-Pager cases are order-proof

**The verifier's findings on R-70 + R-71 (verdict FAIL) and the lead's ruling R-72** — tests and docs only; `src/` and
`base.css` are byte-for-byte as R-71 left them (the version stays 1.0.318, no wheel or installer rebuilt).

1. **The id was unpinned (TEETH, LAW 1).** `:not(#sf-print-guard)` in the unlayered force rule had no product assert:
   the no-layer twin used only `body>*` (0,0,1) and `body.X>:not(.Y)` (0,2,1), both below the id-less rule (0,2,2).
   Measured by the verifier: with `@layer` stripped, a class-only hide of 0,5,1 printed a sheet with no bars and no
   notice on the id-less mutant and a clean sheet on the fix. Ruling: add the shape.
2. **A QC-3 row said SURVIVED on evidence that could not refute it** (the R-70 table above, corrected in place).
3. **`/onepager` in the class tests was order-dependent.** The module's one served session keeps the date window the
   `/onepager?empty-window` cases set, so in a WHOLE-module run (how CI runs it) the class tests' `/onepager` was the
   EMPTY-window One-Pager (6 / 5 sheets on the mutants), in a selected run the default one (2 sheets).
4. **A locator helper that fails inside a playwright route handler** surfaces as a `Page.goto` timeout and cascades
   `Route.fulfill` errors into later, unrelated tests. Backlog, disclosed in HANDOFF ("Deliberately NOT done").

**The plan, attacked (QC-3).**

| Assumption | Verdict |
| --- | --- |
| the new shape is red by PRODUCT name on the id-less mutant | **SURVIVED** — on a copy of the verifier's `force-unlayered-no-id` tree (this module copied in): `test_without_the_layer_the_unlayered_force_still_holds[classes-out-rank-the-force]` failed with `['no marking bar at the top of the sheet', 'no marking bar at the bottom of the sheet', 'no notice on the sheet']`, before it was called green on this tree |
| the new shape is green on the fix | **SURVIVED** — the module 113 passed (this tree); the shape is also held by the layer alone (`test_the_layer_alone_holds_against_every_shape`) |
| the shape is in effect (hides something), so a green is not vacuous | **SURVIVED** — `_hostile` already asserts the rule hides at least one body child under print media |
| the id is needed for this shape and NOT for the two older ones | **SURVIVED** — the new twin: with `@layer` stripped and the id taken out, `body>*` and `body.X>:not(.Y)` stay `[]` (red=False rows), `classes-out-rank-the-force` is the two bar faults plus `no notice on the sheet` |
| the class tests' `/onepager` is the default One-Pager in any order | **SURVIVED after the fix** — pre-fix, a whole-module run (a scratch plugin logging whether `#opHost`, the slide, was drawn): every one of the 14 class-test `/onepager` opens had NO slide (the empty-window page); a selected run had one. Post-fix: all 16 class-test opens drew the slide, in a whole-module run. `_open("/onepager")` now clears the window through the route the empty-window cases set it by (`POST /onepager/window`, `action=clear`) and asserts the slide is drawn, so the page the case names cannot change silently |
| the docs' `/onepager` figure "prints 2 sheets, not one" holds in CI | **SURVIVED, with the method now stated** — the R-70 tree's `base.css` (the mutant `R70-css`), this module, a WHOLE-module run: the four red force-show `/onepager` cases print 2 sheets (`prints 2 sheets, not one`); a selected run of one of them: the same, 2 |

**Tests** (the module 102 -> 113; no existing assert deleted or changed — one `parametrize` list widened, one comment
reworded): `HOSTILE` gains `classes-out-rank-the-force` (feeds the R-70 class test: +6; the layer-alone test: +1); the
no-layer unlayered-force test gains it (+1); the new twin `test_mutation_the_force_without_its_id_goes_red_by_name`
(+3: two `red=False` rows, one red by name). `_open("/onepager")` as above.

## Amended 2026-12-11 (ADR-0568, R-116 Q8 / R-125 / R-128) — rule G in this block; `printguard.js` prints from the top and clears the selection

- **Rule G** joins this ADR's `@media print` block, before `@layer sf-print-guard` and with no id, so the guard module's rule
  census and its id twins find what they expect (DESIGN-H-v3 §2): `html:not(.sf-print-marks) body>.cui-banner{position:relative!important;top:auto;bottom:auto;
  margin:2.6vw 0!important}`. ADR-0568 makes the bars fixed boxes in print; on the GUARDED sheet G puts them back in
  the flow, as this ADR measured them, above and below the notice — left fixed, the top bar covered the notice's first
  line on a landscape sheet of the paged deck (twin mG). Measured on the built tree: the guarded print is still ONE
  sheet, both bars whole, the notice between them, portrait and landscape, at Size 100 % and 175 %, with scripting
  off (HOT-V1: 15 runs in the real dialog). Rule Z (ADR-0568) also keeps the guarded bar whole at Size 175 %, where
  the remedy without it lost "CUI".
- **`printguard.js` does two more things** (each its own synchronous block in its own `try`): on `beforeprint` it
  scrolls the page to 0,0 and on `afterprint` scrolls it back (R-125: at Margins None Chromium clips the fixed bars at
  the foot of every sheet by a band that grows with the scroll offset); and on `beforeprint` it clears the text
  selection (R-128: "Selection only" printed the selected text with no marking). So the Decision's sentence "It reads
  nothing of the page and sends nothing" is amended: it reads where the page is scrolled to and clears the selection;
  it still sends nothing anywhere. With scripting off it does neither — moot, the guard then prints one sheet;
  "Selection only" with scripting off is UNVERIFIED (ADR-0568). Version 1.0.319.
