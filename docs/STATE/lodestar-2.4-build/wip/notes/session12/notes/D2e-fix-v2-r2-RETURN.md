# D2e-fix-v2-r2 RETURN — STATUS: FIXED (D1 TEETH, D2 TEXT) · Opus 5.5 (R-54) · 2026-12-08 ~11:10Z
wt/D2e HEAD == H5 7c0fed12; import printed under the worktree; no predecessor notes. Notes notes/D2e-fix-v2-r2.md; scratch scratch/D2e-fix-v2-r2/.
ONE file changed: tests/lodestar/test_lodestar_progress_page.py (D2e's NEW file). No src change (md5 of the other 11 files == v2-r1's start list). No pin moved.

## D1 (TEETH) — FIXED
- Defect re-proved on MY mutant copy scratch/D2e-fix-v2-r2/mutMD (cp of wt + MD's 3 js lines, byte-identical to v2-r1's mut js):
  progress_page -k "preview or print or sheet or demo" "47 passed, 32 deselected"; studio_browser same -k "7 passed, 73 deselected" (54 survive).
- NEW test `test_a_slide_printed_after_the_demo_restored_it_says_the_states_line[case]`, case in
  {"list, all dates", "list, window", "schedule, all dates", "deck of a list, all dates"} (SOURCES ids: typed lines, clock != data date,
  the window case leaves 1 of 3 off). Steps: state source == typed; runDemo('window'); both window previews' answers seen; premise
  asserted: the last preview that drew a slide says a line != the state's; then ONE JS turn waits until view.demo (id 'window') is set,
  view.slide.L IS the committed page (S.layout / S.pages[at], identity) and the note says "Show all dates restores the whole list.",
  and cancels the demo's one pending step (its 7.2 s stop) so the print meets that moment on any load; print via `_printed`
  (beforeprint, print media); asserts the demo still runs, sheets' keys == the state's pages, `_line_problems(sheets, state line) == []`
  (ONE line per sheet, seen, placed, ink, whole); then stop, state line unchanged.
- BUILD: "4 passed, 79 deselected in 30.66s". MD: "3 failed, 1 passed" RED BY NAME [list, all dates] "line reads '…2 items…'",
  [list, window] "'…1 items…'", [schedule, all dates] "'…1 items…'" (deck green under MD: L is null at K>=2).
- TWINS (next verifier's mutants): T1 no-L (`view.demo && lastPreview ? … : S.source`) "4 failed" (the deck case red too);
  T2 sticky, no demo check (`L && lastPreview ? …`) "3 failed, 1 passed" (the old post-stop print also catches it).
  Scrubber twins: equivalent (a scrub previews `today` only; the line is the window's count + the clock's day — v2's reading).
- QC-3 fell: SOURCES' 4th field is a MINIMUM slide count (the deck shows 3, not 2); boot state has no `pages` (state.get);
  "schedule, window" has no teeth (both demo previews answer no slide, source [None, None]) -> replaced by "schedule, all dates"
  (previews '1 items', None) and recorded in the LATE comment.

## D2 (TEXT) — FIXED
docstring of test_a_deck_of_a_pair_of_schedules_says_its_windows_count: "leaves most of it off" -> "leaves 56 of its 121 rows off".
Probe scratch/D2e-fix-v2-r2/probes/p_share.py (counts from the SERVED pair, no window / 16-31 March; parses the docstring):
RED before "whole 121 kept 65 left off 56 (46%) … says 'leaves most of it off' … RESULT RED" exit 1; GREEN after exit 0.
grep "most of it off" tests/ src/: none. No code, number or assertion moved.

## RE-RUNS / GATE
progress_page WHOLE "83 passed in 124.39s" (79 + 4). ruff "All checks passed!"; format "2069 files already formatted";
mypy "Success: no issues found in 195 source files"; bandit exit 0. No other file reached (only the test file changed; no name
of it is read elsewhere: grep). REBUILD NEEDED status unchanged from D2e's (server.py, lodestar_studio.py/.js/.css — carry-in).

## NUMBERS / LAW 1 for stage E (Fable)
- LAW 1 (new hold): a K=1 slide and a deck printed late in the 'window' demo say the STATE's line (typed): "Source: list.xlsx · 3 items",
  "· 2 items" (window), "Source: plan.xml · 4 items", "Source: long-list.xlsx · 137 items" (K 3) — file::test above.
- NUMBERS: RECORD only — "56 of its 121 rows" (65 kept) in a docstring; already asserted (65) by the test.
## UNVERIFIED: the hold freezes the demo by cancelling its pending stop timer (the moment is real for 1.2 s; extended, not invented).
OWNS-CHANGE: none. Memory: index read; no note bore on this fix; none used.
