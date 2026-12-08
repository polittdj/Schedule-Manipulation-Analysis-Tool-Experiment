# Handoff — 2026-12-08 (LAW 1, ruling R-56: a POLARIS page that printed to several sheets carried the CUI marking on its first and last sheet only — `/help` 21 sheets `[1, 0 x 19, 1]`; every sheet now carries the session's marking top and bottom, drawn in the `@page` margin boxes of a named page chosen by the bar's own class; the in-flow bars print their ground and sit above jarvis's scanline · ADR-0565 · v1.0.317)

> Built by the lead's workflow (sub-agent CUI-b) in its own worktree, branch `claude/cui-marking-every-printed-sheet-1796752103`
> from `main` @ `c04193ae` (#754, v1.0.313). The campaign's open disclosures are carried UNCHANGED in the archived
> 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`; the archive's top section is ADR-0564's (#755, verbatim);
> ADR-0563's section follows it and carries ADR-0563's open items.

STATUS (current) — Highest ADR on disk **ADR-0565** (ADR-0564 is #755's, on `main` @ `231cc3bf`). Version
**1.0.317**: open pull requests #748, #751 and #753 claim 1.0.314, 1.0.315 and 1.0.316. LODESTAR **2.4.0**, untouched
(`base.css` is not one of its members; `build_lodestar.py --check`: current, 1,275,244 bytes). Whether any of this is
on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

## What landed (ADR-0565; one `@media print` block in `base.css`, one browser test module, the wheel, the nine installers)

- **`@page` margin boxes** `@top-center` / `@bottom-center` (bold 8 pt, uppercase, black) inside `@page cui` /
  `@page unclassified`, chosen by `:root:has(>body>.cui-banner.cui|unclassified)`. Chromium paints margin boxes on
  every sheet, outside the content area — nothing is covered. The two strings are pinned word for word to
  `htmlkit.CUI_MARKING` / `UNCLASSIFIED_MARKING` through `_cui_marking`.
- **jarvis's scanline kept off the paper** (the lead's ruling 1): `html[data-theme=jarvis] body::after{display:none}`
  in the same `@media print` block. Printed without background graphics the fixed, full-viewport scanline is ONE
  opaque white rectangle over each sheet's content — `/help` all sheets blank but for the margin marking (the
  module's reader and a `pdftoppm` raster alike). Pinned by `test_a_jarvis_print_shows_its_content_on_every_sheet`
  (red without the rule, green with it, backgrounds off and on) and two twins red by name; the screen unchanged in
  all four themes.
- **The in-flow bars stay** (fallback for a browser without margin boxes), `print-color-adjust: exact` (their ground
  prints: 10.37:1, jarvis 14.41:1 — economy mode had 3.76:1, jarvis ~1:1) and `position:relative; z-index:2` (above
  jarvis's fixed `body::after` scanline). `chrome.py` untouched; the screen unchanged.
- **`tests/web/test_cui_marking_every_sheet_browser.py`** (30 tests; the computed browser census picks it up): prints
  with Chromium and reads the paper with a std-lib PDF reader (CI's browser job has no poppler). Per sheet: ONE line in
  each margin band, the page's own text, 8 pt (less 0.5), and its ink AS PRINTED — the fill alpha composited over the
  ground — at 4.5:1 or more.

## What was measured (Chromium 158, `page.pdf`, per-sheet `pdftotext`; candidates appended to the served `base.css`)

- **Pristine:** `/help` 21 `[1,0x19,1]` (Letter and A4); no-slide `/onepager` 6 `[1,0,0,0,0,1]` / A4 5; `/analysis/TP5`
  11 with the LAST sheet unmarked; `/` 4 `[1,0,1,0]`.
- **Fell:** `position:fixed` bars (repeat, but over 2-34 words of content per sheet; offset into the margin still
  overlaps); table header/footer groups (no repeat; `/analysis` lost every marking); `string-set` (unsupported).
- **Survived:** named-page margin boxes — `/help`, no-slide `/onepager`, `/analysis/TP5`, `/`, `/launch`,
  `/onepager-compare`, `/settings`, Letter and A4: every sheet's first and last line is the marking, sheet counts
  unchanged; UNCLASSIFIED session (no CUI text anywhere); Spanish session (24 sheets); explicit margins 0-25 mm,
  `preferCSSPageSize`, Chrome's own header/footer; all four themes, backgrounds off and on — 21:1.
- **The instrument:** the test's PDF reader agrees with `pdftotext` on all 16 dumped PDFs (per-sheet counts; heights
  within 2 pt of `-bbox`).

## How it was verified

- The module: **30 tests collected, 30 passed** on the worktree (default fonts, /help 21 sheets; and under CI's font
  set, 22 sheets — the sheet counts are derived from the PDF, never typed); against a scratch copy of the tree with
  `231cc3bf`'s `base.css` (no R-56 block): **29 failed, 1 passed, 1 error**, under both font sets (the 1 pass is the
  hand-built reader test, which never loads `base.css`). Mutation twins in the suite, red by name: block removed (all
  42 sheet-bands; 44 under CI's fonts), `@page cui:first` (sheets 2-21 exactly; 2-22 under CI's), top only (every bottom band), **the 8 pt size check and its
  twin** (`font:700 1pt`, Letter and A4: every sheet-band "marking is 1.0 pt"), **the alpha check and its twin**
  (`color:rgba(0,0,0,.06)`, Letter and A4: every sheet-band "illegible … alpha 0.06 … 1.1:1"; red first: the previous
  `_faults` returned 0 faults on that PDF), bars in jarvis without the block, the block as `@media all` ("the screen
  changes"); the reader's alpha state (`gs`, `q` / `Q`, forms, lowest of a line) on a hand-built sheet, five reader
  mutants red. In scratch: z-index removed, `print-color-adjust` removed, text one letter short, ink `#ddd`, 7 pt,
  `#fff`, pages' strings swapped, `text-indent:-3000px`, `max-height:1px`, `@page` bottom margin 0 — each red by its
  own name.
- CSP / air-gap / banner / theme selection (22 modules): 303 passed, 3 skipped, 18 xfailed. `tests/installer/` 75
  passed. Gate on the final tree: see SESSION-LOG's last TWO bullets of the ADR-0565 entry
  ("Final tree, wheel and gate" — the wheel, the file count, the statics; "Final tree (CUI-fix-r64)" — the test counts),
  not the builder's earlier gate bullets.

## Deliberately NOT fixed — separate tasks (each is beyond R-56; the lead's rulings 4 and 5)

- **The sysmon telemetry HUD prints** (fixed, bottom right) on sheets beside the bottom bar.
- **`build_installers.py`'s shallow-boundary guard misses in a linked worktree** (reads `<git-dir>/shallow`; the list
  is in the common dir): it pinned the graft boundary `60d75e93` without refusing. Rebuilt with
  `SF_MPXJ_REF=163d1942…` (the ref `main`'s installers carry; tree-identical, verified by the tool).
- **LIMIT: the supported print path is a Chromium-based browser (Edge, Windows' default, and Chrome).** The margin-box
  marking is a Chromium feature; Firefox / Safari still print the in-flow bars on the first and last sheet only (the
  lead's ruling 8; no detection, no print-time warning). Not run there: UNVERIFIED as a print. The real print
  dialog's "Margins: None" is UNVERIFIED too.
- The One-Pager's slide sheets (#738, stage Pj) are not on `main` and were not assumed.

## Traps this work paid for

- **pdftotext prints uppercase** (the bar's `text-transform`): a case-sensitive probe reads "no marking" everywhere.
- **`page.emulate_media("screen")` before `page.pdf()` prints SCREEN media** — reset with `media=None`.
- **A cross-load screen diff is noise** (live sysmon meters, lazily built tips): compare inside ONE page, rules
  removed and restored in one synchronous step.
- **A light ink with backgrounds off is darkened by Chromium, not dropped** (`#ddd` printed as 0.54 grey) — measure the
  paper, not the computed style.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
