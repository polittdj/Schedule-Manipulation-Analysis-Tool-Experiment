# Brief D2e' — the page's line, the five-painter judge PER SLIDE, the archive (PLAN 10; plan9's D2e CHANGED)

Your id: `D2e'` (worktree `$B/wt/D2e2`, notes `$B/notes/D2e2.md`). Group G9, ALONE; after G8 (P6c) is carried in — the LAST group (REVISED by P10-revise: new groups).
Read `$B/plan10/briefs/_COMMON-10.txt` WHOLE first, then plan9's `_COMMON-D2.txt` and plan9's brief BELOW — where THIS HEADER and plan9
disagree, THIS HEADER WINS. Never end your turn on a run; ONE browser / LibreOffice at a time.

## You OWN (PLAN 10)
`src/schedule_forensics/web/lodestar_studio.py` (P6 owned it in G5), `tests/reports/test_onepager_painters_render.py`, NEW
`tests/lodestar/test_lodestar_progress_page.py`, and the rebuild of `lodestar/LODESTAR.pyz` (`python tools/lodestar/build_lodestar.py`,
then `--check`).

## WHAT CHANGED FROM PLAN9
- THE FIVE PAINTERS AGREE PER SLIDE (PLAN-10 (d)): for one schedule pair that needs 2 slides AND carries percent, extras and a target:
  the deck (LibreOffice → PDF → `pdftotext -bbox`), the PDF (`pdftotext`), and LODESTAR's page DOM (`dom_scene` per slide host) each
  yield, for slide k, layout k's texts, slack runs and extras-bearing labels; done spans and marks counted per slide where they exist
  (deck shape names, PDF `% Done…` comments, DOM classes). POLARIS²'s two browser painters are judged on ONE-slide layouts (unpaged).
- The tests that read LODESTAR's left-off rendering (`test_onepager_painters_render.py::test_poppler_reads_the_rows_left_off_on_the_page_after_the_slide`,
  `::test_libreoffice_reads_the_rows_left_off_in_the_decks_notes`) are about the UNPAGED path: they stay as they are (POLARIS²'s). ADD
  their paged twins: a 3-slide LODESTAR PDF has no annex page and poppler reads 3 pages; LibreOffice reads 3 slides and no left-off notes.
- `_SLACK_WHERE` (ruling 15's line) as plan9 says; the page now also shows the no-Stop sentence (S) and the slides sentence (P1) — read
  them on the rendered page once.
- THE ARCHIVE once, then `tests/lodestar/test_lodestar_pyz.py` and the Python 3.10 file
  (`LODESTAR_PYTHON310=/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10 python -m pytest tests/lodestar/test_lodestar_py310.py`).
- RENDERS (LOOK at most 6): the real pair (`Large Test File` / `Large Test File2`, your scratch) with the lead's mapping (S8-lead: the 9th
  flag, the 26th swimlane field) — how many slides at 5.0 pt (the planner did NOT run it: UNVERIFIED), and Unique ID 6997's bar: where its
  shading ends (expect 7 Feb 2025 under `PROGRESS_END = "stop"`: `done_part` 0.7376 of its 1 Nov 2024 – 14 Mar 2025 bar). REVISED
  [P10B-10, D2p]: ADD the browser test that a 2-slide schedule shows done spans in BOTH hosts (moved from D2p). Counts and Unique IDs only in your notes.

────────────────────────── plan9's brief D2e, as attacked and revised (TESTIMONY under the header above) ──────────────────────────
# Brief D2e — THE CLOSE OF D2: the page's line (ruling 15), five painters agree, the archive, the renders (group G4, alone)

Your id: `D2e`. Group G4, ALONE; after G3 (D2p) is carried in. Read `$B/plan9/briefs/_COMMON-D2.txt` (part of this brief) — EXCEPT
its ARCHIVE line: the archive IS yours here. CONTRACT parts: ruling 15, D5 (the section's lines), D6, G34, G38, G49, R-L1 (7).
Plan sections (a) row 16, (d) FIVE PAINTERS AGREE, (f), (g).

## You OWN
`src/schedule_forensics/web/lodestar_studio.py`, `tests/reports/test_onepager_painters_render.py`, NEW
`tests/lodestar/test_lodestar_progress_page.py`, and the rebuild of `lodestar/LODESTAR.pyz` (`python tools/lodestar/build_lodestar.py`).

## IN (anchors by name: `_SLACK_WHERE`, `_slack_section`, `SCHEDULE_HELP`, `_plain_line`; `page_space_painters.libreoffice_pdf`,
## `pdf_words`, `pdf_scene`, `dom_scene`, `unplaced`)
1. `_SLACK_WHERE` loses its last clause "the slide itself does not draw driving slack yet." and says instead, in one sentence, what
   the slide does: e.g. "With “show driving slack” on, the slide writes each task's value after its name." — no "row", "column",
   "sheet" (B11's census: `tests/lodestar/test_lodestar_schedule_words.py` — you do NOT own it: if your sentence needs its `TABLE`,
   STOP and report). If `SCHEDULE_HELP` says nothing of shading, add ONE clause: "the finished part of each bar is shaded from its %
   complete". `grep -rn "yet" src/schedule_forensics/web/lodestar_studio.py` and report every other line that promises a later stage.
2. FIVE PAINTERS AGREE (plan (d)): ONE schedule pair (hand-built, through the real LODESTAR server: target set, show + change on, two
   extras, bars at 0 / 40 / 100 %), its layout, and: the pptx through `libreoffice_pdf` → `pdf_words`; the pdf → `pdf_words`; LODESTAR's
   DOM (`dom_scene`); Polaris²'s two pages from the same layout JSON. Each yields the same multiset of slack runs and extras-bearing
   labels as the layout (TEXT: the pptx through `libreoffice_pdf` → `pdf_words`, the pdf → `pdf_words`, the DOM → `dom_scene` with
   `painted.problems == []` — REVISED [D2B-03]); and the same count of done spans and marks, read WHERE THEY EXIST (REVISED [D2B-07]):
   the deck's XML shape names `Done: …` / `Done mark: …`, the PDF content stream's `% Done: …` / `% Done mark: …` comments, the DOM's
   `*-done-span` / `*-done-mark` classes — never the PDF LibreOffice makes from the deck (it carries no countable span).
3. Rebuild the archive; `tests/lodestar/test_lodestar_pyz.py` green; `LODESTAR_PYTHON310=/root/.local/share/uv/python/cpython-3.10-
   linux-x86_64-gnu/bin/python3.10 python -m pytest tests/lodestar/test_lodestar_py310.py` green; a 3.10 probe through the `.pyz` that
   lays out and exports one shaded pair.

## OUT
Every painter and token (done); the version and README (stage F); ruling 16.

## Red first
- `tests/lodestar/test_lodestar_progress_page.py::test_the_page_no_longer_says_the_slide_draws_no_slack` — RED today (the clause is
  there); `::test_the_page_says_what_the_slide_draws_with_show_on` ; `::test_the_page_only_names_are_not_printed_with_the_slack_run_on`
  (R-L1 (7): a not-drawn target's name in no print, scripting on and off — LAW 1 — the lead's model checks this).
- `tests/reports/test_onepager_painters_render.py::test_five_painters_agree_on_the_runs_and_the_spans_of_a_schedule_pair` — RED by
  mutant: one painter (a scratch copy of `onepager_compare.js`) skipping the slack tspan → named by painter.
MUST HOLD: the whole LODESTAR test directory's non-browser files one at a time (`tests/lodestar/*.py` minus `*_browser.py`), then
`tests/lodestar/test_lodestar_studio_browser.py` and `test_lodestar_frame_browser.py`; `tests/reports/test_record_2_2.py`.

## Renders (LOOK at at most 6)
The studio's Compare page with the pair: four views (4) and print (1) — the slide, its legend, the section's line; one Polaris² Compare
render (1). Write what you saw.

## Gate
The common gate whole; then report the lines the lead needs for the carry-in: the archive's `--check`, the 3.10 lines.
Return as the common block says, plus the new `_SLACK_WHERE` text verbatim and the five painters' agreement table (painter → runs,
labels, spans, marks).
