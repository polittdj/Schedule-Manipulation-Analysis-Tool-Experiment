# PjCI-r57 notes (R-57 item 2: MutationObserver re-fit) — W = wt/PjCI (d5935f66 + PjCI-fix's test change)
- 17:xx start. Read R-57 whole and PjCI-fix-RETURN. Prototype P1 diff = one comment + one observer line per painter, after fonts.ready.
- RED (pristine src, CI fonts): test_the_sheets..._translator red at :504 (1,'texts run off the slide',2,'of',157,13.36) — same as PjCI-fix.
- SRC: onepager.js / onepager_compare.js paint(): +2 comment lines (R-57) + 1 observer line after fonts.ready (= P1's line). node --check OK. diff: scratch/PjCI-r57/src.diff
- PROBE (scratch/PjCI-r57/probe_screen.py, es + stub, screen, every slide via pager), CI fonts, first 24+24 cases:
  pristine: 31 slides with texts past the viewBox (0.54 .. 59.9 units); fixed: 0 of 59 slides. Logs sweep_pristine_ci.log / sweep_fixed_ci.log.
- NEW TEST test_a_translated_slide_keeps_its_texts_inside_it_on_screen (TIMELINE_K2 both slides, COMPARE_K1):
  pristine CI fonts: red by name on timeline (slide 1, op-label 3.76 units); compare half alone (scratch copy of the file, loop cut to compare): red by name (op-legend-text 10.75).
  mutant "only onepager.js fixed": red by name on compare. fixed: both tests green under CI fonts.
- ruff: 2 findings in my edit (E501 docstring line, B023 lambda in loop) fixed (wrap; `lambda e, errors=errors:`). Then ruff check . clean, format --check clean (2125 files), node --check both OK.
- WHOLE deck file, final test file + fix: default fonts 58 passed (132 s); CI fonts 58 passed (128 s).
- page_space_browser (default fonts): 44 passed in 451.72 s.
- LODESTAR: build_lodestar.py --check "is current (1,848,003 bytes)" — the pyz does not carry onepager*.js.
- tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep... RED: exactly onepager.js + onepager_compare.js "content drifted" = REBUILD NEEDED (wheel + installers), expected for any packaged src edit.
- three files (default fonts): 2 failed, 50 passed = caption ...last_band_on_both_pages[3] and [40] (495.978 > 496.5); SAME two reds, same value, on PRISTINE src -> environment-only, not this change.
- RE-RED on the FINAL test file (md5 pinned), pristine src, CI fonts: both tests red by name; compare half alone (scratch copy) red by name.
- Default fonts, pristine src: the new test and the translator test both PASS -> on the build machine's fonts (Calibri -> Carlito) neither has teeth; teeth are on CI's font set only (where CI runs them).
  Tried a doubled stub ("<<MODEL t t>>", scratch/PjCI-r57/long_stub): red on default fonts pristine, BUT red WITH the fix too: op-month-label "Dec Dec" 4.31 units past — texts that have no cell are not in `fits` (outside R-57). Not adopted; the file keeps the existing stub.
- UNTRANSLATED (R-57's byte clause, probe_dom.py: #opHost/#opcHost outerHTML sha256, English, no translate request): pristine == fixed for 14 cases default fonts and 8 cases CI fonts. Caveat: every probed case holds 0 texts untranslated, so the refit is a no-op there by construction.
- FINAL: W = d5935f66 + PjCI-fix's test change + my 2 src files (+3 lines each) + 1 new test + 1 docstring paragraph. ruff clean, format clean, node --check OK.
