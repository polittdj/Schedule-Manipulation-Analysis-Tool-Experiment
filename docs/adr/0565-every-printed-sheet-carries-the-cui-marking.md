# ADR-0565 — Every printed sheet of a POLARIS page carries the session's marking, top and bottom

**Status:** Accepted · **Date:** 2026-12-08 · **Extends:** ADR-0426 (one derivation of the marking),
DESIGN-SYSTEM §6 ("CUI bars top+bottom on every page and every print") · **Ruling:** R-56 (Law 1)

## Context

The two `.cui-banner` bars (`web/chrome.py`'s `_LAYOUT`, styled in `static/base.css`) sit in the page's
flow, so a page that prints to more than one sheet carried the marking on its first and last sheet only.
Measured on `c04193ae` (v1.0.313), Chromium 158 `page.pdf`, the marking counted per sheet with `pdftotext`:

| Page | Letter | A4 |
| --- | --- | --- |
| `/help` | 21 sheets `[1, 0 x 19, 1]` | 21 sheets, the same |
| `/onepager`, a date window that holds nothing | 6 `[1,0,0,0,0,1]` (2-5 hold task names) | 5 `[1,0,0,0,1]` |
| `/analysis/TP5` | 11 `[1, 0 x 8, 1, 0]` — the LAST sheet unmarked | the same |
| `/` (home, one schedule) | 4 `[1,0,1,0]` | 3 `[1,0,1]` |

Two more defects of the same marking were found while measuring legibility (raster of the printed sheet,
`pdftoppm`, contrast of the bar's ink on its ground): with Chrome's default of background graphics OFF the
in-flow bar printed its light ink on bare paper — 3.76:1 in console / daylight / apollo — and in **jarvis**
the bar printed at ~1:1, because `html[data-theme=jarvis] body::after` (the fixed scanline, `z-index:1`,
`mix-blend-mode:screen`) whites out the whole printed page area, the bar with it.

## The plan, attacked (QC-3)

Every candidate was served by appending it to `/static/base.css` through a page route (the CSP in force),
and every claim measured on the paper — `/help`, the no-slide `/onepager`, `/analysis/TP5`, `/`, Letter and A4:

| Assumption | Verdict |
| --- | --- |
| `position:fixed` bars under `@media print` repeat on every sheet without covering content | **FELL** — they repeat, but sit over 2-34 words of content per sheet; moved into the `@page` margin (`top:-9mm`) they still overlap and some sheets lose them |
| `display:table-header-group` / `table-footer-group` bars on a `display:table` body repeat | **FELL** — no repeat; `/analysis` lost the marking on all 25 sheets |
| `string-set` / `string()` carries the bar's own text into a margin box | **FELL** — Chromium 158 has no `string-set` (counts = baseline) |
| `@page` margin boxes paint on every sheet | **SURVIVED** — 2 per sheet, every sheet, outside the content area |
| a named page (`@page cui` / `@page unclassified`) chosen by `:root:has(>body>.cui-banner.<class>)` puts the right text on every sheet | **SURVIVED** — every sheet of all four pages, both sizes: the top AND bottom line is the marking, 0 words overlap it, the sheet counts are unchanged |
| an UNCLASSIFIED session prints its own text and no CUI text | **SURVIVED** |
| a Spanish session: the bar is `data-no-i18n`, so its text stays the standard wording, and the print matches it | **SURVIVED** (24 sheets) |
| explicit margins 0 / 5 / 14 / 25 mm, `preferCSSPageSize`, Chrome's own header/footer (`display_header_footer`) | **SURVIVED** — every sheet marked in each |
| the margin marking is legible in all four themes, backgrounds off and on | **SURVIVED** — 21:1 in every case (black on the paper) |
| `/launch`, `/onepager-compare`, `/settings` | **SURVIVED** — every sheet marked |

## Decision

`base.css` gains one `@media print` block:

1. `@page` margin boxes `@top-center` / `@bottom-center`, bold 8 pt, uppercase, letter-spaced, **black**
   (the design system's fixed-marking-colour exception) — legible on paper in every theme.
2. `@page cui` and `@page unclassified` hold the two texts; `:root:has(>body>.cui-banner.cui){page:cui}` (and
   the unclassified twin) choose the page by the bar's OWN class — the class `_cui_marking` decides.
3. The in-flow bars stay (a browser without margin boxes still marks the first and last sheet), print their
   own ground (`print-color-adjust: exact`: 10.37:1, jarvis 14.41:1) and sit above jarvis's scanline
   (`position:relative; z-index:2`).
4. `html[data-theme=jarvis] body::after{display:none}` keeps jarvis's decorative scanline (`hud.css`: fixed,
   full-viewport, `mix-blend-mode:screen`) off the paper (the lead's ruling 1). Printed without background
   graphics, Chromium paints it as ONE opaque white rectangle over every sheet's content, after the content:
   `/help` came out with all of its sheets blank but for the margin marking (by the module's reader and by a
   `pdftoppm` raster alike). Witness: `test_a_jarvis_print_shows_its_content_on_every_sheet` (the reader keeps
   paint order and counts a content glyph run as shown unless a later opaque solid fill covers it; `/help` and
   the no-slide `/onepager`, backgrounds off and on; red on the merged branch without the rule, green with it).
   Twins, red by name: `test_mutation_the_scanline_blanks_every_jarvis_sheet_by_name` (the rule removed: every
   sheet) and `test_mutation_the_scanline_rule_on_screen_changes_the_screen` (the rule served outside print: the
   screen snapshot, which now includes the root's and body's pseudo-elements, changes). The screen is unchanged
   in all four themes.

`chrome.py` is not touched; on screen nothing changes.

**A second copy of the marking text.** The text cannot reach a margin box from the bar under this Chromium
(no `string-set`) and the strict CSP does not forbid inline styles, but an inline `<style>` would change
every page's markup; the two strings therefore live in `base.css`, pinned word for word to
`htmlkit.CUI_MARKING` / `UNCLASSIFIED_MARKING` (via `_cui_marking` for every `Classification`) by
`test_each_named_page_draws_the_session_marking_word_for_word`, and the browser test compares the printed
text with each page's own bar.

## Verification

`tests/web/test_cui_marking_every_sheet_browser.py` (25 tests, in CI's computed browser census) prints with
Chromium and reads the PAPER with a std-lib PDF reader (xref, streams by their own `/Length`, `ToUnicode`
maps, the CTM, fill colours) — CI's browser job has no poppler. The reader was checked against `pdftotext`
on 16 PDFs (pristine and changed, four pages, both sizes): the same per-sheet marking count on every sheet,
and the marking's height on the sheet within 2 pt of `pdftotext -bbox`. Per sheet it asserts ONE line in
the top margin band and ONE in the bottom, each the page's own bar text, at 4.5:1 or more on the ground
under it. `/help` and the no-slide `/onepager` on Letter and A4; an UNCLASSIFIED session (no CUI text on
any sheet); a Spanish session; four themes x backgrounds off/on plus the in-flow bars; the screen — every
element's box and every computed property, the block removed and restored inside one page in one
synchronous step, in all four themes.

- **Sheet counts follow the fonts.** `/help` prints 21 Letter sheets on the measuring machine and 22 under
  CI's font set (CI's browser job failed three mutation twins that typed `21`). The module never types a
  count measured on one machine: each twin derives the expected faults from the sheets the PDF HAS (every
  sheet 1..n, 2..n, every bottom band) with a lower bound (`PAGES`: `/help` >= 10, the no-slide One-Pager
  >= 3) so it still proves a multi-sheet print. Run under both font sets: green on the default fonts (21
  sheets) and under CI's (22); the three twins were red under CI's fonts before this change (`22 == 21`).
- **Red on `c04193ae`:** the module run against a scratch copy whose `base.css` is `c04193ae`'s — 25 failed,
  1 error (the mutation twins cannot find the block), 0 passed.
- **Mutation twins, red by name, in the suite:** the block removed → all 42 sheet-bands; scoped to
  `@page cui:first` → sheets 2-21 exactly; top only → every bottom band; the bars without the block in
  jarvis → "ground does not print" + "an overlay covers it"; the block served as `@media all` → "the screen
  changes". Outside the suite (scratch): z-index removed, `print-color-adjust` removed, the text one letter
  short, the ink `#ddd` → each red by its own name.

## Consequences

- Every sheet carries the marking twice where the in-flow bar also prints (first and last): the margin
  line and the bar. Over-marking, never under.
- **LIMIT — the supported print path is a Chromium-based browser** (Edge, Windows' default, and Chrome): the
  margin-box marking is a Chromium feature (margin boxes arrived in Chromium 131). Firefox and Safari still
  print the in-flow bars on the FIRST and LAST sheet only, exactly as before this ADR (the lead's ruling 8) — a
  page that prints to more than two sheets is under-marked there. There is no browser detection and no
  print-time warning in this PR. Not measured: Firefox / Safari were not run; the limit is the feature's
  availability, stated, not a print observed (UNVERIFIED as a print).
- A user who sets the print dialog's margins to "None" — measured through Playwright's explicit `margin=0`,
  the CSS `@page` margin still held and the marking printed; the real dialog's "None" is UNVERIFIED.
- v1.0.317 (#748, #751, #753 hold 1.0.314-316); the wheel and the nine installers rebuilt. LODESTAR is
  untouched (`base.css` is not one of its members; `build_lodestar.py --check` current).

## Deliberately NOT done (each beyond R-56; the HUD and the installer guard are separate tasks, the lead's rulings 4 and 5)

- **The sysmon telemetry HUD prints** (fixed, bottom right) on sheets, beside the bottom bar.
- **`tools/installer/build_installers.py`'s shallow-boundary guard reads `<git-dir>/shallow`**, which in a
  linked worktree is `.git/worktrees/<name>/` — the boundary list lives in the COMMON dir. In this worktree
  it pinned the graft boundary `60d75e93` without refusing; the installers were rebuilt with
  `SF_MPXJ_REF=163d1942…` (the ref `main`'s installers carry; its `tools/mpxj` tree verified identical).
- The One-Pager's slide sheets (#738, stage Pj) are not on `main` and were not assumed.
