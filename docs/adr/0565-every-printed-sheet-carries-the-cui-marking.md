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

`tests/web/test_cui_marking_every_sheet_browser.py` (30 tests, in CI's computed browser census) prints with
Chromium and reads the PAPER with a std-lib PDF reader (xref, streams by their own `/Length`, `ToUnicode`
maps, the CTM, fill colours) — CI's browser job has no poppler. The reader was checked against `pdftotext`
on 16 PDFs (pristine and changed, four pages, both sizes): the same per-sheet marking count on every sheet,
and the marking's height on the sheet within 2 pt of `pdftotext -bbox`. Per sheet it asserts ONE line in
the top margin band and ONE in the bottom, each the page's own bar text, set at the declared 8 pt (less 0.5 pt:
a 1 pt marking is a dotted line) and in an ink at 4.5:1 or more on the ground under it — the ink AS PRINTED, the
fill alpha (`/ca`, set by `gs`) composited over its ground, `alpha x ink + (1 - alpha) x ground` per channel,
before the contrast is taken: a marking at 6% prints as nothing however black it is (the reader keeps the alpha
through `q` / `Q` and into form XObjects, and records each line's lowest). `/help` and the no-slide `/onepager` on Letter and A4; an UNCLASSIFIED session (no CUI text on
any sheet); a Spanish session; four themes x backgrounds off/on plus the in-flow bars; the screen — every
element's box and every computed property, the block removed and restored inside one page in one
synchronous step, in all four themes.

- **Sheet counts follow the fonts.** `/help` prints 21 Letter sheets on the measuring machine and 22 under
  CI's font set (CI's browser job failed three mutation twins that typed `21`). The module never types a
  count measured on one machine: each twin derives the expected faults from the sheets the PDF HAS (every
  sheet 1..n, 2..n, every bottom band) with a lower bound (`PAGES`: `/help` >= 10, the no-slide One-Pager
  >= 3) so it still proves a multi-sheet print. Run under both font sets: green on the default fonts (21
  sheets) and under CI's (22); the three twins were red under CI's fonts before this change (`22 == 21`).
- **Green:** 30 tests collected; 30 passed on the worktree under the default fonts (/help 21 sheets) and 30 passed
  under CI's font set (22 sheets).
- **Red on the pre-R-56 `base.css`** (`231cc3bf`'s, which has no R-56 block): the module run against a scratch
  copy of the tree with that file — **29 failed, 1 passed, 1 error**, under the default fonts and under CI's alike.
  The 1 error is raised at the teardown of `test_mutation_the_scanline_rule_on_screen_changes_the_screen`:
  closing the browser re-raises that twin's route assertion ("the scanline rule is not where the mutation expects
  it" — the old `base.css` has no scanline rule to rewrite); the 1 pass is the hand-built reader
  test (`test_the_paper_keeps_the_fill_alpha_through_q_Q_and_forms`), which reads a synthetic sheet and never
  loads `base.css`.
- **Mutation twins, red by name, in the suite:** the block removed → all 42 sheet-bands (44 under CI's fonts); scoped to
  `@page cui:first` → sheets 2-21 exactly (2-22 under CI's); top only → every bottom band; **the 8 pt size check and its twin**
  `test_mutation_the_marking_size_goes_red_by_name` (Letter, A4: `font:700 1pt` in both margin boxes → every
  sheet-band "marking is 1.0 pt"); **the alpha check and its twin** `test_mutation_the_marking_alpha_goes_red_by_name`
  (Letter, A4: both margin boxes `color:rgba(0,0,0,.06)` → every sheet-band "illegible: ink (0.00, 0.00, 0.00) at
  alpha 0.06 over (1.00, 1.00, 1.00) prints as (0.94, 0.94, 0.94), 1.1:1"; red first: the module's previous
  `_faults` returned 0 faults on that mutant's PDF, 21 sheets, both sizes, while a 100 dpi raster of its bands holds
  no dark pixel); the bars without the block in jarvis → "ground does not print" + "an overlay covers it"; the
  block served as `@media all` → "the screen changes". The reader's alpha state (`gs`, `q` / `Q`, forms, the lowest
  alpha of a line) is held by `test_the_paper_keeps_the_fill_alpha_through_q_Q_and_forms` on a hand-built sheet
  (a margin box sets its alpha once, outside any `q`, so a browser twin cannot see those three): five reader
  mutants — `gs` ignored, `Q` not restoring the alpha, `q` saving 1.0, a form not inheriting, the last run's alpha
  instead of the lowest — each red there. Outside the suite (scratch): z-index removed, `print-color-adjust`
  removed, the text one letter short, the ink `#ddd`, 7 pt, `#fff`, the two pages' strings swapped,
  `text-indent:-3000px`, `max-height:1px`, `@page` bottom margin 0 → each red by its own name.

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

## Amended 2026-12-11 (ADR-0568, R-100 / R-104 / R-116) — "None" is REFUTED; the bars are also fixed boxes

- **The UNVERIFIED line above is REFUTED.** In Chromium 158's REAL print dialog at **Margins: None** the margin boxes
  are placed off the paper (the top line at y = -3.2 pt, no bottom line): sheets 2..n-1 of every multi-sheet page
  printed with NO marking (`/help` on Letter sheets 2-22 of 23, on A4 2-20 of 21; R-100), and at Minimum with
  "Headers and footers" on the TOP marking was lost on sheets 2..24 of 24 (HOT-V1 N3). Playwright's explicit
  `margin=0` (the measurement this ADR relied on) is not the dialog's None.
- **What changes in this ADR's block** (ADR-0568 has each rule and its measurement): the margin boxes STAY (R-116 Q1);
  the two `.cui-banner` bars are ALSO fixed boxes in print (rules B / T / U: `position:fixed!important`, 2vw, black on
  white, inset 2.6vw, above every other fixed box), with room reserved on every sheet (rule R, `box-decoration-break:
  clone`, `body:not(.op-paged)`); so the QC-3 row "position:fixed bars … FELL — they sit over 2-34 words" no longer
  describes the shipped CSS (measured `under 0` on every sheet). This ADR's "Deliberately NOT done" item **the sysmon
  HUD prints** is now DONE: rule H hides it in print. Rule Z (`html{zoom:1!important}`) keeps the screen's Size off the
  paper; rule F (`:not(:root):fullscreen{display:none!important}`) keeps a full-screen chart off it.
- The browser LIMIT above (Firefox / Safari mark the first and last sheet only) is unchanged; ADR-0566 still prints
  one sheet there. Version 1.0.319.
