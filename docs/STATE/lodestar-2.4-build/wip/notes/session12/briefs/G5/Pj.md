DRAFT at d20f393d BEFORE G4 — the attacker re-checks every line at the G4 head
Read FIRST, WHOLE: `_COMMON-R3.txt` (A178 BLOCK wins), LEAD-RULINGS A176, A177, A178 (R-22, R-28, R-33, R-34, R-36, R-37 bite), the
G4 briefs Pq / Pb as A178 amends them (the interface planned against). AFTER-G4 = rests on G4 output: re-find it at the G4 head.
# Brief Pj (PLAN-R, G5) — POLARIS²'s SCRIPTS ON THE DECK: the pager, linking on the page shown, print of K marked sheets

id `Pj` · G5 beside D2e (no shared file: CROSS-STAGE 2) · after Pq (G4), D2p (G3) · worktree `$B/wt/Pj` at the head the lead names
(else STOP) · notes `$B/notes/Pj.md` · scratch `$B/scratch/Pj/`. The operator (2026-12-06, Q2): "One at a time, arrows". Drafted on
`$B/scratch/Pj-brief/t` (`git archive d20f393d`); probes `$B/scratch/Pj-brief/probes/` (`p1_deck.py`, `p3_k.py`; browser `b1_h.py`,
`b2_proto.py` — an INSTRUMENT in H's page, not the build). THE TASK: at K ≥ 2 POLARIS²'s two One-Pager pages show
the deck a slide at a time (◀ ▶ and the arrow keys), picking a logic link works on the slide shown and across slides, and print gives
every slide its own sheet carrying both marking strips and the source line (R-37). At K = 1 nothing changes on screen.

## You OWN
src: `web/static/onepager.js`, `web/static/onepager_compare.js`, `web/static/onepager_links.js`, `web/static/app.css`.
`chartframe.js` is NOT yours (WHAT FELL 1). tests: the five POLARIS² browser files `tests/web/test_onepager_{browser,caption_browser,
compare_browser,links_browser,page_space_browser}.py` (edit only on a printed red, except R-34's extension below); NEW
`tests/web/test_onepager_deck_browser.py`. NOT yours: `web/onepager*.py` (no G5 owner; Pq's in G4), `web/app.py`, `chrome.py`,
`base.css`, every other static file, `tests/web/test_r11_panel_contract.py`, `tests/web/test_dd_line_ledger.py`. Anything more:
`OWNS-CHANGE REQUESTED: <file> because <printed line>` and STOP that part.

## IN — anchors by name (re-find each in YOUR worktree; found at H by grep)
`onepager.js`: `paint(host, L)` (returns the svg; the axis call `SFChartFrame.axisTitles(` at L162 — PINNED, P8), `boot` (reads `#opData`, `paint`, then `SFOnePagerLinks.paint(svg, L)` and
`SFOnePagerLinks.wire(host, "op")` ONCE), `window.SFOnePager`, `init`. `onepager_compare.js`: the same
(`#opcHost`, `#opcData`, `tip.label = L.status_label`, axis call L220, `window.SFOnePagerCompare`). `onepager_links.js`: `paint(svg, L)`
(page-local `L.links`), `ring`, `wire(host, prefix)` (ONE delegated click on the HOST; `mark()` re-rings from the `#{prefix}LinkFrom` /
`LinkTo` selects), `land`, `window.SFOnePagerLinks = { paint, wire }`. `app.css`: `.op-host`, `.op-svg`, `@media print{.op-svg{border:0}}`,
`chartframe.js` (read only): `frame(host)` (one `.cf-bar` per `.chart-host`; an observer re-applies
zoom on repaint; `.cf-max` fallback), `boot` (DOMContentLoaded, registered in `<head>`, so it frames the host before `onepager.js`'s `init`). `base.css` (read only): A5 `@media print` (`[data-noprint]{display:none!important}`,
`@page{margin:14mm}`), `.cui-banner`. `web/onepager.py` / `onepager_compare.py` (read only): `_onepager_body` / `_onepager_compare_body`
(`#opHost.op-host.chart-host`, `#opData` / `#opcData`, `prov-chip` = `slide_sentences`' third value), `_SCRIPT`;
`chrome.py` `_cui_marking` (the banners AND the exports' `marking`). Deck (Pa, at H): `reports.onepager.deck_json` / `onepager_compare.
compare_deck_json` = `{"pages", "size", "continued", "more"}`, `slide_of`. AFTER-G4 (Pq, R-28 / R-33): `<script id=opPages|opcPages
type="application/json">` = the whole deck JSON at K ≥ 2 ONLY; `#opData` / `#opcData` = page 1; `#opDeckNote` / `#opcDeckNote`
(`class="notice ok" role=status`, K ≥ 2 only, one constant); read-me "What you see is one slide of the K:".

## QC-3 — premises EXECUTED at H (printed lines; re-run yours at the G4 head before the first edit)
- P0 import: `…/Pj-brief/t/src/schedule_forensics/__init__.py`. Every anchor above found by name (grep line numbers in notes).
- P1 THE DECK THE SCRIPT WILL READ (`p1_deck.py`, 3 s): `timeline-005-dense+long-tasks K 2` items `[58, 52]`, subtitles end `slide 1 of 2`
  / `slide 2 of 2`, keys `110 unique 110`; `timeline-017-capacity+links K 2` links per page `[1, 0]`, one note on EACH page (`… is on slide
  2.` / `… is on slide 1.`); `timeline-014-many-lanes+long-lanes+links K 2` links per page `[0, 1]` (ATK-Pq-09: the drawn link is on page
  2); `compare-068-many-lanes+long-lanes K 3` items `[35, 30, 32]`, `continued [[], [0], []] more [[12], [], []]`, keys `97 unique 91
  none 7`; `timeline-008-full-span+links K 1` links 3. Page keys hold NO marking or source (compare: `prior_source` / `current_source`
  = file names) — R-37's premise SURVIVED.
- P2 THE TOOLBAR (`b1_h.py`, 4.5 s): `cfbars 1, hosts 1, sftools 1` per page; painting page 2 into `#opHost` through `SFOnePager.paint`
  → `cfbars 1 … width '100%' … items 52 … sub '… slide 2 of 2'` (one `.cf-bar` serves every page; chartframe's observer re-applies the
  zoom). pageerrors `[]`.
- P3 LINKING (b1): the From select holds `111` options incl. a page-2 key (every deck item); a click on a page-2 item after ONE `wire` →
  FROM set, `1` ring; `wire` called TWICE then a click → from `''` rings `0` — a second `wire` per repaint TOGGLES THE PICK OFF.
- P4 KEYS: `grep -rlE 'ArrowLeft|ArrowRight|PageUp|PageDown' static/*.js` → nothing (exit 1): no script on these pages binds them;
  `beforeprint` only in `app.js` / `path.js` (not loaded by `chrome.py` / `_SCRIPT`). b1 at H: ArrowRight + PageDown from the body →
  `scrollY 0 → 831` (PageDown scrolls the page natively; a focused select takes ← / → by browser default — T3 checks).
- P5 MARKING (b1): `banner==marking True` — both `.cui-banner` texts equal `_cui_marking(st)[1]` (`'Controlled Unclassified Information
  • CUI'`), the string `app.py` hands every export (`_cls, marking = _cui_marking(st)`). SOURCE: the page's `.prov-chip` reads `SOURCE:
  list-008.xlsx · DATA DATE 2026-03-04` (Compare: `PRIOR: … · CURRENT: … · DATA DATE …`); the exports' `source=` is `Source: {doc.source}
  · {n} items · generated {made} by POLARIS²` (`onepager_actions.py` `onepager_pptx`) — NOT the same string (Q-Pj1).
- P6 H'S PRINT (b1, `page.pdf`, the browser's whole-page print, base.css A5): K 1 `timeline-008` Letter `sheets 3` marking per sheet
  `[1, 0, 1]`, SOURCE `[F, T, F]` — the sheet holding the slide carries NO marking strip; A4 `2` `[1, 1]`. Dense `timeline-005` (one slide
  at H): `2` / `2`. A pre-existing LAW 1 gap (Q-Pj2), like R-32's studio gap.
- P7 THE PRINT PROTOTYPE (`b2_proto.py`, 6.7 s, an instrument in H's page: `#opPrintPages` appended to `body`, one `.op-print-page` per
  deck page = a strip with the banner's class + text, a host painted with page k, the prov text, a bottom strip; `body.op-paged >
  :not(#opPrintPages){display:none}`; `break-after:page`): `timeline-005 K 2` Letter `2` / A4 `2` sheets, marking per sheet `[2, 2]`,
  SOURCE `[T, T]`; `compare-068 K 3` `3` / `3`, marking `[2, 2, 2]`; TWIN without `break-after` → `1` / `2` sheets. pageerrors `[]`.
- P8 PINS ON THESE FILES (not yours): `test_r11_panel_contract.py` `("onepager.js", 162, "38799617…")`, `("onepager_compare.js", 220,
  "3a6754c5…")` and `test_dd_line_ledger.py` `("onepager.js", 162)`, `("onepager_compare.js", 220)` — the axis call's LINE and bytes. Add
  code only BELOW L162 / L220 (`boot`, `intake` already are). `test_terminal_catch_conflations.py` counts `.catch` sites (`== 27`);
  `test_accessibility.py` sweeps `setInterval(`; `test_intake_manifest.py` pins the static count; `test_axis_titles.py` classifies every
  `*.js`: no `.catch(`, no `setInterval(`, NO new static file.
- P9 THE OTHER FOUR BROWSER FILES ARE K = 1 (`p3_k.py`): caption `n 3` / `n 40` `timeline K 1 compare K 1`; links `ROWS 5`, long rows 6;
  `test_onepager_browser.py` / `_compare_browser.py` load the template / `dsheets`: all hold on Pj's K = 1 path.
- P10 ARCHIVE: none of `onepager*.js`, `app.css`, `chartframe.js` is in `build_lodestar.static_assets()` (20 assets): no pyz rebuild.
- AFTER-G4 (Pq, R-34): `test_onepager_page_space_browser.py::test_the_page_as_painted_keeps_the_slide[compare-dense|timeline-dense]` and
  `test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named[daylight-dense-var(--panel)-5]` judge PAGE 1 against `#opPages`'s page 1
  (Pq's re-pin). Read Pq's re-pinned lines; this brief extends them (R-34: "Pj extends to EVERY page through the pager").

## BUILD (paint only what the deck gives: no K, count or word of your own beyond the pager's)
1. BOOT ON THE DECK (both scripts; all new code BELOW the axis call, P8). No `#opPages` / `#opcPages` (K = 1): H's boot exactly — no
   element, class, attribute or listener effect (K = 1 DOM census, T1). Else `pages = JSON.parse(…).pages`; `at` (0-based, BUILD 6);
   paint `pages[at]` into the SAME host with the page's `paint` + `SFOnePagerLinks.paint`; `wire` stays ONCE per host (P3). A blob that
   fails to parse or holds < 2 pages: paint `#opData` as H, no pager. Remove `#opDeckNote` / `#opcDeckNote` when the
   pager is built (R-33; AFTER-G4 ids). Compare: `tip.label` from the page painted.
2. THE PAGER, built by the script ONLY at K ≥ 2, right after the host's frame (`host.closest(".cf-frame") || host` — chartframe frames
   the host first: its listener is registered in `<head>`; Q-Pj4): `<div id=opPager class=op-pager role=group aria-label="Slides"
   data-noprint>` = `button#opPagePrev` (aria-label "Previous slide") · `span#opPageOf` ("Slide k of K", `aria-live=polite`) ·
   `button#opPageNext` ("Next slide"); Compare `opcPager` / `opcPagePrev` / `opcPageOf` / `opcPageNext`. Disabled at the ends, no wrap.
   A page change is client-only: paint page k, re-mark the picks (BUILD 4); the zoom holds (P2).
3. KEYS (R-36's rule, the studio's twin): ← / → page when K ≥ 2, focus NOT in a field (`input`, `select`, `textarea`,
   contenteditable — P4: a focused select takes ← / →), no Ctrl / Meta / Alt / Shift; PageUp / PageDown ONLY with focus inside
   the host's frame or the pager, or in full screen (`document.fullscreenElement` / `.cf-max`) — elsewhere the page scrolls as at H.
   `preventDefault` only when the key pages.
4. LINKING ON THE PAGE SHOWN (`onepager_links.js`): `wire` unchanged in effect and called once; NEW `SFOnePagerLinks.mark(host, prefix)`
   (or `wire` returning its `mark`) that the page change calls, so FROM / TO rings follow the page shown; picking FROM on one slide and TO
   on another works through the selects (P3). Painting stays page-local (`L.links`; P1 `[0, 1]`). `land()` unchanged.
5. PRINT (P7's pattern; ATK-Pb-04): ONE builder that first removes any `#opPrintPages`; on `beforeprint`: body class `op-paged`,
   `#opPrintPages` appended to `body`, one `.op-print-page` per page = top strip (a div with the `.cui-banner`'s class and textContent),
   a host painted with page k (+ its links), the source line (Q-Pj1: the `.prov-chip`'s textContent), bottom strip (`… bottom`);
   removed with the class on `afterprint`. Built VISIBLE (`squeeze` measures nothing on a hidden text: its `catch`). app.css (tokens
   only; the strips reuse base.css's `.cui-banner` classes): screen `#opPrintPages{display:none}`, `body.op-paged #opPrintPages{display:
   block}`; print `body.op-paged>:not(#opPrintPages){display:none!important}`, `.op-print-page{break-after:page;break-inside:avoid}`,
   `:last-child{break-after:auto}`, the svg 100 % wide. Q-Pj2: the same path at K = 1 (DEFAULT).
6. THE PAGE SHOWN: `at` = 0 on boot unless Q-Pj3's restore applies; kept while < K, else K − 1.
7. WORDS (the operator's to reword): "Slide k of K", "Previous slide", "Next slide", "Slides" — nothing else; counts only.
8. R-22: no span, mark, run or progress legend on POLARIS²; colours are the deck's (`laneVar(ln.color)`): nothing to do.
9. `ui-change` DoD: four themes (console, daylight, apollo, jarvis), tokens only, the pager off the slide, focus visible.

## Red first — NEW `tests/web/test_onepager_deck_browser.py` (ONE browser, `chrome_kwargs()`, pageerrors `[]`;
## sessions `page_space_population.session` served as `page_space_browser`'s fixture does; expected values from `#opPages`)
- T1 `test_one_slide_has_no_pager_and_the_old_dom[timeline|compare]` — `timeline-008` (K 1), a K = 1 Compare (print its K): no
  `#opPager` / `#opcPager`, `.op-pager`, `#opPrintPages`; DOM census outside the host (elements, sha256 of sorted ids) == the literal
  printed at the G4 head with H's scripts (AFTER-G4). Green there by design; twin M1.
- T2 `test_the_pager_walks_the_deck[timeline|compare]` — `timeline-005` (K 2), `compare-068` (K 3; ATK-Pq-01: compare-014 carries risks):
  "Slide 1 of K"; Next → painted `[data-key]` == page 2's keys (compare: plus its keyless `.opc-item`s by count), subtitle ends `slide 2
  of K`; Prev; ends disabled; `#opDeckNote` in the served HTML, gone after boot. RED at the G4 head: no pager. Twin M5.
- T3 `test_the_keys_page_only_where_they_should` — → / ←; focus in `#opLinkFrom`: → changes the select, not the page; Shift+→ pages
  nothing; PageDown from the body scrolls (`scrollY` > 0) and pages nothing; PageDown with focus on `#opPageNext` pages. Twin M4.
- T4 `test_a_link_is_picked_across_slides` — `timeline-017` (K 2): click a page-1 item → FROM ring; Next; click a page-2 item → TO ring;
  both selects set; Prev → the FROM ring on page 1; after three page changes one click still sets FROM. RED: no re-mark. Twin M3.
- T5 `test_each_slide_paints_its_own_links` — `timeline-014`: `.op-link` per page == `pages[k].links` (0, 1).
- T6 `test_print_gives_every_slide_its_own_marked_sheet[timeline-005|compare-068|timeline-008]` — `page.pdf` Letter AND A4, `pdfinfo` →
  sheets == K; `pdftotext` per sheet, whitespace flattened (letter-spaced banner): marking TWICE, source line once; after print no
  `#opPrintPages`, `.op-bar` == the page shown's; builder twice → still K; reset `emulate_media(media=None)`. RED: K 1 Letter `[1, 0, 1]`
  (P6). Twin M2.
- T7 `test_the_slide_shown_survives_a_reload` (Q-Pj3) — on slide 2, Apply the title form → "Slide 2 of K"; Clear + upload → slide 1.
- T8 `test_full_screen_pages_with_the_keys` — ⤢ (or `.cf-max`): → pages; one `.cf-bar`; zoom label unchanged.
- T9 LAW 1 `test_the_slides_and_the_sheets_carry_the_marks_as_text` — a K ≥ 2 list with MARKS `Area & "Team" </script><b>'s` as a
  page-2 task and its swimlane, SENTINEL `S1<b>&"'` in an unselected column G on every row (ATK-Pq-02/04): slide 2 and its sheet show
  the names whole as text; `b` count == the unmarked page's; the sentinel in no byte of the DOM nor the PDF text.
- T10 `test_the_pager_reads_in_every_theme[console|daylight|apollo|jarvis]` — its text ≥ 4.5:1 on its ground, its box off the svg's.
`test_onepager_page_space_browser.py` (R-34, AFTER-G4 on Pq's re-pin): `test_the_page_as_painted_keeps_the_slide[compare-dense|
timeline-dense]` walks EVERY page through the pager, each judged against `#opPages.pages[k]` as Pq judges page 1, the union of painted
items == the case's rows, each once; the lower-ink mutant `[daylight-dense-var(--panel)-5]` is planted on the page that draws lane 5.
Each SEEN red by name on the G4 head (no pager to walk).

## Pins that move
`test_onepager_page_space_browser.py`: ONLY R-34's three (above), reason "every slide is shown, one at a time (operator Q2)". Nothing
else in the five files (P9: K = 1). `test_r11_panel_contract.py` / `test_dd_line_ledger.py`: HOLD (code below L162 / L220) — a red there
is yours to undo, never to re-pin.

## MUST HOLD (planner's guess; PLAN-R 3 decides; ONE pytest at a time)
The five POLARIS² browser files (env-only `caption …[3]` / `[40]`); the twelve POLARIS² non-browser files (PLAN-R 3; Pj changes no
server byte); tripwire `tests/reports/test_record_2_2.py` ("22 passed"); the static readers `tests/web/test_{axis_titles,dd_line_ledger,
r11_panel_contract,terminal_catch_conflations,accessibility,r10_performance_contract (`[jarvis]` env-only),render_throw_is_not_a_load_
failure_browser,chartframe_load_order_browser,print_noprint,ui_control_effect_census,no_inline_event_handlers}.py`, `tests/audit/test_
audit_20260923_{tst,doc}.py`, `tests/guards/test_{audit_report_wp8,intake_manifest,browser_resolver}.py`, `tests/lodestar/test_lodestar_
{page_hygiene,server}.py` (worktree); the 28 files that read `app.css` (`grep -rlE 'app\.css' tests`) and `tests/installer`, one file at a
time (wheel "REBUILD NEEDED" expected; a ledger red is a DEFECT). grep `tests/` for every name you add or change
(`opPager`, `op-pager`, `opPrintPages`, `op-paged`, `SFOnePagerLinks.mark`, `opDeckNote`); run each file naming it.

## Mutants (cap 5 — raised; a scratch COPY or a `page.route` rewrite; each red BY NAME)
M1 pager built at K = 1 → T1. M2 print pages without `break-after` → T6 (P7's twin: `1` ≠ 2, `2` ≠ 3). M3 the page change calls `wire`
again → T4 (P3: the pick toggles off). M4 the key handler without the field check → T3. M5 `#opDeckNote` left in place → T2.

## Gate
The common gate; `node --check` each touched `.js`, one per call; ruff / format on the new test file; mypy / bandit unchanged (no `src`
Python). `git diff --stat`: three `.js`, `app.css`, tests. NO archive member: no pyz rebuild (P10).

## Renders (budget 6; `chrome_kwargs()`; `$B/scratch/Pj/shots/`; LOOK at 3, one line each)
`timeline-005` slide 2 + pager in console, daylight, apollo, jarvis (4); `compare-068` slide 3 daylight (1); a printed sheet as PNG
(`pdftoppm`) (1). LOOK: console slide 2 (pager legible, off the slide), daylight compare slide 3, the sheet (both strips, the source line,
the slide whole).

## NUMBERS — the lead's model checks this
K = `pages.length` (never counted by the script otherwise); "Slide k of K"; slide k painted == `pages[k-1]` (keys, links per page:
`timeline-014` `[0, 1]`); sheets == K on Letter AND A4 (`timeline-005` 2, `compare-068` 3, K 1 → 1 under Q-Pj2's default).
## LAW 1 — the lead's model checks this
Every printed sheet carries BOTH marking strips (the `.cui-banner` text, equal to the exports' `marking` — P5) and the source line
(Q-Pj1); K = 1's pre-existing gap (P6) closed by Q-Pj2's default; slides painted by the painters' `el()` (textContent only), the
sentinel nowhere; the pager and `sessionStorage` (Q-Pj3) hold counts and an integer only; nothing of the data in an attribute.

## CROSS-STAGE (printed lines force each)
1. Pq (G4) — reads `#opPages` / `#opcPages` (R-28) and removes `#opDeckNote` / `#opcDeckNote` (R-33): every server word the pager
   needs is Pq's (Pj owns no `web/onepager*.py`). AFTER-G4: the ids, the notice's constant, `links_list`'s "drawn" (ATK-Pq-09: a link
   listed as drawn sits on a later slide — the pager makes it reachable).
2. D2e (G5) — owns `web/lodestar_studio.py`, `test_onepager_painters_render.py`, a NEW lodestar test: no file shared (PLAN-R rows).
3. Pb (G4) — the studio's pager, keys (R-36) and print (R-32) are the pattern; no shared file; the two pagers' words: the operator's.
4. Pe (G6) — judges each POLARIS² page as painted and LAW 1 per sheet (NEW `tests/web/test_onepager_deck_render.py`).
5. `test_r11_panel_contract.py` / `test_dd_line_ledger.py` (no G5 owner): P8's rule keeps them; else OWNS-CHANGE.

## LEAD DECISIONS (default built · cost of each side)
- Q-Pj1 THE SOURCE LINE on a sheet: DEFAULT the page's `.prov-chip` text (P5; "page-level data", R-37) · vs the exports'
  `source=` string (R-32's choice for the studio) — a data attribute from `web/onepager*.py` (OWNS-CHANGE; no G5 owner) moving K = 1's HTML.
- Q-Pj2 K = 1 PRINT: DEFAULT the same one-marked-sheet path (R-32 precedent "K = 1 included"; H's Letter print leaves the slide's sheet
  unmarked, P6) · cost: the print no longer carries the take-away and notices (the exports do) · vs H's whole-page print at K = 1 (the
  LAW 1 gap recorded for Pe).
- Q-Pj3 THE SLIDE SHOWN ACROSS A RELOAD (every POLARIS² control is a form POST + reload): DEFAULT `sessionStorage` per path holding `at`,
  K and page 1's title only, restored when K and title match · vs always slide 1 (cost: a link added on slide 3 lands on slide 1).
- Q-Pj4 PAGER PLACE: DEFAULT after the chart frame (in ⤢ full screen hidden; the keys page) · vs inside `.cf-frame` (visible in full
  screen; couples to chartframe's markup — a DOM insert, no `chartframe.js` edit).
- Q-Pj5 SHEET ORIENTATION: DEFAULT portrait (base.css `@page{margin:14mm}`; P7: K sheets, both sizes) · vs landscape by a named page:
  UNVERIFIED in this Chromium, one more sheet test.

## WHAT FELL (older claims false at H)
1. PLAN-R's "`chartframe.js` only if one toolbar per page is wrong": P2 — one `.cf-bar` per host serves every slide painted into it: NOT owned.
2. "POLARIS²'s print path" as a slide print: none exists — the browser prints the whole page (base.css A5), the marking is the document's
   top / bottom banner, so a middle sheet carries none (P6). Pj builds the slide print (BUILD 5).
3. "repaint, then wire" (boot's order, per page): a second `wire` toggles the pick off (P3).
4. compare-014 as the K ≥ 2 Compare fixture: carries risks POLARIS² never draws (ATK-Pq-01) → compare-068.
5. PageUp / PageDown "page the deck": they scroll the page (P4; ATK-Pb-03) — R-36's narrower rule.
UNVERIFIED: `page.pdf()` firing `beforeprint` / `afterprint` on THESE pages (Pb P7 measured the studio; T6 red first proves it); full
screen in headless Chromium; Q-Pj5's landscape; every AFTER-G4 line; the look.

## RETURN (≤ 300 words; `$B/notes/Pj-RETURN.md` and your answer): the common list + each P / AFTER-G4 line re-printed at your head,
K and sheets per fixture, the three LOOKs, R-34's re-pins (old → new), the Q-Pj defaults as built, OWNS-CHANGE, NUMBERS / LAW 1 lines.
