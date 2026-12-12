# Pj RETURN (G5; two agents: the first stopped by a container restart at 00:47Z, the second finished) · 2026-12-08 01:21Z
STATUS: BUILT. Worktree wt/Pj @ H5 7c0fed12 (printed). Notes notes/Pj.md (sections: QC-3, RED / GREEN, MUTANTS, SUCCESSOR, STAGE-E lines).
BUILT (4 src, all static, no archive member): onepager_links.js section 4 (`SFOnePagerLinks.arrival / pages / deck / mark`: pager, keys, one-shot, print
sheets), the two page boots (below the axis call: still :162 / :220), app.css (pager; `@page opslide{size:landscape}`; off-screen laid-out sheets).
No new static file, no `.catch(`. Defaults as ruled: source = host `data-source` (R-44); one marked LANDSCAPE sheet per slide at every K; one-shot
slide index (R-45); pager after the frame, glyphs ‹ › (R-52); ← / → pan while `.cf-scroll` overflows; `#op(c)DeckNote` removed when the pager stands.
RED / GREEN (`python -u -m pytest <file> -q -p no:cacheprovider`)
- NEW tests/web/test_onepager_deck_browser.py: H5 "26 failed, 1 passed" (first 27) + "7 failed, 3 passed, 21 deselected" (4 added) + "7 failed,
  28 deselected" (my 7 ids) -> build "35 passed in 71.39s". Green on H5 BY DESIGN: the K = 1 census x2 (teeth: M1) and the blob-does-not-parse test.
- tests/web/test_onepager_page_space_browser.py: H5 `-k` the re-pinned set "9 failed, 1 passed, 34 deselected" -> build "44 passed in 482.66s".
PINS MOVED (page-space file, reason "every slide is shown, one at a time", R-34 / R-45): `…keeps_the_slide[compare-dense|timeline-dense]` walk EVERY
slide (page k's Expect = `deck_oracle._page_expect`); `…every_text_inside_a_bar…[4 themes]` every slide; `…lower_ink_is_named[daylight-dense-var(--ink)-4]`
-> `[…-4-1]`, `[console-operator-var(--ink)-2]` -> `[…-2-1]` (a `slide` parameter), NEW `[daylight-dense-var(--panel)-5-2]`; NEW C9 test
`test_every_slide_of_every_deck_of_the_population_is_painted_through_the_pager`: 44 + 64 decks, 96 + 139 slides, NONE dropped.
MUTANTS (10 = the cap; scratch copy; each red by name): M1 pager at K 1 -> one_slide_has_no_pager x2 · M2 no break-after -> print_gives x3 (by computed
break-after: the PDF count alone cannot tell) · M3 wire again -> a_link_is_picked x2 · M4 no field check -> the_keys_page x2 · C2 no print-color-adjust
(in M5's seat) -> print_gives x5 · C7a slide 1's links -> each_slide_paints_its_own_links · C7b innerHTML -> marks_as_text x2 · F2 portrait ->
print_gives x5 · F7 key removed only with a pager -> the_slide_shown_survives · F8a strips-only shield -> not_handed_to_the_translator.
GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195"; bandit exit 0; node --check x3 ok.
MUST HOLD, one process per file (out/musthold.out + musthold2.out, 85 files): all green except env-only caption [3] / [40] and r10 [jarvis]; tripwire
"22 passed"; deck_page "19 passed"; source "25 passed"; 14 census files, 17 guards, lodestar_server "197 passed", lodestar_pyz "36 passed" green.
REBUILD NEEDED (expected): tests/installer `test_embedded_wheel_is_in_lockstep_with_the_source_tree` names exactly my 4 files. No pyz rebuild.
NUMBERS (stage E; D = the deck file, S = the page-space file)
N1 / N2 / N3 D::test_the_pager_walks_the_deck[timeline|compare] (K 2 / 3 = pages.length = headline "on K slides"; Compare: read-me K, R-27),
D::test_each_slide_paints_its_own_links ([0, 1]) · N4 D::test_print_gives_every_slide_its_own_marked_sheet[5 ids] + …one_item…[2]: sheets == K on Letter
AND A4, every /MediaBox landscape (measured 792x612, 843x596): timeline-005 K 2 -> 2, compare-068 K 3 -> 3, timeline-008 / compare-039
K 1 -> 1 · N5 S (above) · N6 R-35 RECORD: compare-068 slide 2's "(continued)" part draws 1 row, its box
counts the swimlane's 3 and names a slide-1 row · N13 RECORD: every sheet says the DOCUMENT's count ("110 items" on sheets of 58 and 52; windowed
"42 items" / "41 rows"; "1 items" / "1 rows") — the server's line, held equal to `data-source` as served.
LAW 1 (stage E) L1 / L2 / L3 D::test_print_gives…[5] (strips == the page's banner == `_cui_marking`, UNCLASSIFIED too; ONE line == the attribute
AS SERVED; print-color-adjust exact), D::test_a_host_without_a_source_prints_no_source_line · L4 / L5 D::test_the_slides_and_the_sheets_carry_the_
marks_as_text[3] (print-media DOM) · L6 D::test_the_slide_shown_survives_one_form_post_and_nothing_else, D::test_each_of_the_pages_own_forms_
keeps_the_slide_shown[2] (ONE integer between submit and arrival) · L7 D::test_print_gives…[timeline-k2] (/help stays portrait) · L8 D::…not_handed_
to_the_translator (stub) + D::test_the_pages_own_catalog_rewrites_the_marking_only_where_it_is_not_shielded (unpatched) · ink on white
D::test_the_source_line_prints_in_an_ink_that_reads_on_white[4].
NEW SENTENCES A PERSON READS: "Slide k of K" (`#opPageOf` / `#opcPageOf`, under the chart frame, K >= 2); "Previous slide" / "Next slide" (aria-label
and title of ‹ ›); "Slides" (the pager's group label) — the studio's very words and glyphs (printed). On each printed sheet, nothing of mine: the
session's marking twice (the page's banner) and the server's line, e.g. "Source: list-005.xlsx · 110 items · generated 2026-12-08 by POLARIS²".
GONE at K >= 2: "This page draws slide 1 of {k}. …". COST (R-44): the page's take-away, notes, link list and table no longer print.
RENDERS (6 made, 3 looked at): console slide 2 (pager legible, off the slide); the sheet (both strips, slide whole, line black on white; a DARK
view's slide prints dark — H5's own CSS gives the same fill under print media); daylight Compare slide 3 (› greyed).
QC-3, WHAT FELL: (1) amendment 5a's path (upload from a no-slide page still draws none) -> T7 walks "Show all dates"; (2) full screen wider than
~1436 px: H5's own slide overflows its frame, so there ← / → pan and PageUp / PageDown page (remedy measured, NOT built); (3) the browser writes `"`
in a file name as %22 -> the marks FILE is loaded by the upload's action; (4) my own: Compare's frame and link form sit below the fold.
UNVERIFIED: the blob-does-not-parse test and the catalog control have NO mutant (cap spent); the PDF text layer on CI (local poppler only: sentinel
0 on 7 sheets); a real print dialog and any browser but this Chromium (named pages); the blob / no-source / translator / ink tests run on /onepager
only (one shared function); three renders not looked at; PLAN-R and CONTRACT not read whole; the predecessor's probes b1-b6 and 8 mutants not re-run.
FINDINGS: (a) C9's 2x rule is wall time on a shared machine: the same load 325.32 s (H5) vs 482.66 s = 1.48x (first agent's pair 241.05 / 396.11 = 1.64x);
only the cross pair reads 2.002x. (b) F16: the control census loads /onepager empty — `opPagePrev` / `opPageNext` are censused nowhere (Pe).
(c) A One-Pager page with NO slide prints as at H5, the whole page (read in the code: no host, no listener — not run). STOPPED: nothing. OWNS-CHANGE: none.
