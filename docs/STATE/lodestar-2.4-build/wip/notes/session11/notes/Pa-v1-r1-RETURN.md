# Pa-v1-r1 RETURN (A177): FIX-NEEDED
Scratch `$B/scratch/Pa-v1-r1/`: HEAD and build copies with imports proven, plus `probes/`. The worktree is untouched (diff md5 `5502fe7b…` before and after).

## Defect
1. A red that is not one of R-1's three. `pytest tests/lodestar/test_lodestar_schedule_words.py` (worktree) printed `1 failed, 110 passed`, with `FAILED …::test_the_census_sees_the_sheet_words_of_an_excel_session`. The printed line was `Extra items in the right set:`. The control's literal set still names `reports.onepager.build_layout.draw`, and that set is outside TABLE. R-10 grants Pa TABLE entries only, so the lead must grant that literal (`_timeline.draw`). Pa-fix-v1 has already asked for it (OWNS-CHANGE).

## Verified
- **Layout file.** HEAD copy: `22 failed, 1 passed`, failing on `AttributeError … 'DECK_FLOOR'` (U1 passes; it is a premise). Build: `23 passed`.
- **Deck file.** `3 failed, 45 passed`, and the reds are exactly R-1's three. My census over 728 decks printed:
  - compare-264: `slide_pair` 1.
  - A26/A17: off_slide 1+1. A28: text_on_text 41. A19: text_on_text 35. All four are K=1.
  - `dates_not_once` 46 over 9 decks. All 46 are "old label + extras run".
- **LENS A.** My probe runs on HEAD's code with the ladder ending at (7.0, 5.0), chips kept and the whole list's timescale. Against the build it gave:
  - One page: 531 = 531, no disagreements.
  - K: 0 of 679 disagree. Size: 0 disagree. Gutter: 0 disagree.
  - 526 byte-equal. The five AT_THE_FLOOR by name are at 5.0 (old 4.6).
  - Deck faults 0: every item and risk drawn once, one size, chips kept, "(continued)" only on lane name/lines/chip, colours by deck index.
  - Old-layout digests, HEAD vs build: 679, 0 differ. Old-seam functions are AST-equal.
  - LAW 1 probe: clean.
- **R-9**, min of 5 (load 1.86→1.93): LP11 0.706 s, stress 5.364 s. Both 0.001-s twins red.
- **R-10 AST:** both draws first differ at body[10]. Not verbatim.
- **Mutants M1–M8:** M1, M2, M3, M5, M6, M7 and M8 red by name. M4 red by `size_differs`. Survivor M9 (dropping `nl = label`) is equivalent: `max(L, min(L, ·)) = L`.
- **Must-hold (48 files):** green except the defect and the 2 pdfdetach (environment-only). record_2_2 `22 passed`.
- **Gate:** clean. mypy 195. py3.10 via a scratch pyz: ok. pyz `2 failed`: REBUILD NEEDED.

UNVERIFIED: 1a (non-monotone); the real files' K; L-9 not re-derived.
