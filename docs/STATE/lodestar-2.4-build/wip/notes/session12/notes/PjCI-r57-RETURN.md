# PjCI-r57 RETURN — FIXED (R-57 item 2 applied in W; every requested run green, except 2 named environment-only reds)
W = wt/PjCI (d5935f66, uncommitted): src/.../static/onepager.js, onepager_compare.js (+3 lines each), tests/web/test_onepager_deck_browser.py (PjCI-fix's change kept + 1 test + 1 docstring paragraph). No git writes.

## Product (= P1's line plus a comment naming R-57), placed after the fonts.ready re-fit in paint():
  // R-57 (A178): a text the page translator rewrites has a new length, so fit it to its cell
  // again (fitting sets attributes only, which this does not observe: it cannot re-trigger)
  if (window.MutationObserver) new MutationObserver(function () { if (svg.isConnected) fitAll(fits); }).observe(svg, { childList: true, subtree: true, characterData: true });
- Diff: scratch/PjCI-r57/src.diff. node --check on both files: OK.

## (1) Red first, under CI's fonts (fc/fonts-ci.conf)
- test_the_sheets_and_the_count_are_not_handed_to_the_translator, src as in HEAD: red at :504 (1, 'texts run off the slide', 2, 'of', 157, 13.36). With the fix: green.
- NEW test_a_translated_slide_keeps_its_texts_inside_it_on_screen. Setup: Spanish session, the same "<<MODEL t>>" stub, TIMELINE_K2 (both slides through the pager) and COMPARE_K1. A witness is added after each slide's texts and waits until it comes back rewritten. Then no text of the slide on screen may end past the viewBox (getScreenCTM, > 0.1 units).
  - src as in HEAD: red by name on the Timeline (slide 1: op-label 3.76 units, plus two more).
  - The Compare half alone (a scratch copy of the file with the loop cut down to Compare): red by name (op-legend-text, 10.75 units).
  - Mutant "only onepager.js fixed": red by name on the Compare.
  - With the fix: green.
  - All of these were re-run on the FINAL file (md5 pinned).
- Probe (probe_screen.py, 48 cases, every slide, CI fonts, the stub): HEAD has 31 slides with texts past the viewBox (0.54 to 59.9 units). The fix leaves 0 of 59.

## (2) Runs with the fix
- test_onepager_deck_browser.py WHOLE:
  - default fonts: 58 passed (132 s)
  - CI fonts: 58 passed (128 s)
- test_onepager_page_space_browser.py, default fonts: 44 passed (452 s).
- test_onepager_browser.py + test_onepager_links_browser.py + test_onepager_caption_browser.py, default fonts: 2 failed, 50 passed.
  - The 2 reds are caption ...clears_the_last_band_on_both_pages[3] and [40] (495.978 > 496.5). They are red with the SAME value on HEAD's src, so they come from the environment.

## (3) Static checks
- ruff check .: All checks passed.
- ruff format --check .: 2125 files already formatted.
  - My first edit had E501 and B023. Both were fixed BEFORE the final runs.

## RECORDS (for the lead; no ruling needed)
- No teeth on the build machine's fonts. With default fonts (Calibri resolves to Carlito) and HEAD's src, BOTH translator tests PASS. Their teeth are on CI's font set only, which is where CI runs them.
  - A doubled stub ("<<MODEL t t>>") would be red on default fonts too. But it is ALSO red with the fix: a month label "Dec Dec" ends 4.31 units past. Texts with no cell are not in `fits`, which is outside R-57. Not adopted.
- R-57's untranslated clause: #opHost / #opcHost outerHTML is equal before and after the fix (sha256, English, 0 translate requests) for 14 cases on default fonts and 8 on CI fonts.
  - Caveat: every probed case holds 0 texts untranslated, so there the refit does nothing by construction.
- REBUILD NEEDED: tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree is red, naming exactly onepager.js and onepager_compare.js as "content drifted". The wheel and installers need regenerating.
  - LODESTAR is unaffected: build_lodestar.py --check reports "current (1,848,003 bytes)", and the pyz does not carry these files.
- UNVERIFIED: CI itself (Chrome 159, the runner's exact fonts), until the next run.
