# Pa-v1-r2 RETURN (A177): FIX-NEEDED (one defect; it waits on a lead grant)
Scratch `$B/scratch/Pa-v1-r2/` holds a HEAD copy, a build copy (diff md5 `5502fe7b…` plus the new file), probes, mutants and a pyz. Both imports were proven. The worktree was not touched: the diff md5 was the same at start and end.

## Defect
1. The words census is red, and it is not one of R-1's three reds. `pytest tests/lodestar/test_lodestar_schedule_words.py` gives `1 failed, 110 passed` on the build and `110 passed` on HEAD. The failure is `test_the_census_sees_the_sheet_words_of_an_excel_session`, with `Extra items in the right set:`. The literal `"reports.onepager.build_layout.draw"` at :1270 is outside TABLE, so R-10 does not cover it. The lead must grant changing it to `_timeline.draw`.

## Verified
- **Layout file.** HEAD copy: `22 failed, 1 passed`. Every failure is an AttributeError for a missing name; the one pass is U1. Build: `23 passed in 263.55s`.
- **Deck file.** `3 failed, 45 passed`, and the three are exactly R-1's:
  - compare-264: `slide_pair` 1. These are two distinct matched rows named 'Structures', each drawn whole on its own page.
  - A26 and A17: `off_slide` legend, 1 each. A28: `text_on_text` year, 41. A19: `text_on_text` year, 35. All four are K=1 pages that equal the old slide.
  - `dates_not_once`: 46 of 46 are the old label followed by the selected extras, in selection order.
- **LENS A.** My own HEAD probe (sub-lists, ladder ending (7.0, 5.0), chips kept) agrees with the build:
  - One page: 531 = 531. K: 0 of 728 disagree. Size: 0 disagree.
  - 526 cases are byte-equal to the old slide. The five AT_THE_FLOOR cases, by name, are at 5.0 (old 4.6).
  - 117 decks have K ≥ 2.
  - Across all decks: every item drawn once, one size, one gutter, chips kept, colours by deck index.
  - "(continued)" appears only on lane names, their lines and their chips.
  - The old seam's layouts are unmoved: 0 of 728 differ. Its functions are AST-equal.
  - LAW 1: the sentinel appears nowhere, and the marks are never escaped.
- **R-9.** Min of 5 runs, load about 2: LP11 0.71 s, stress 4.54 s. Both 0.001-s twins are red.
- **R-10.** The AST check finds both draws differ at statement 10, so they are not verbatim. `slides_note` gives "every compared task" for a schedule pair.
- **Mutants.** MA, MB, MC, MF, MG, MD and ML are all red by name. There are no survivors.
- **Other runs.** record_2_2 `22 passed`. The 64 must-hold files are green apart from environment reds. pyz has 2 reds, so a rebuild is needed. The py3.10 pyz probe is ok, and the gate is clean (mypy reports 195 files).

UNVERIFIED: 1a; the real files' K, apart from LP11's 4.
