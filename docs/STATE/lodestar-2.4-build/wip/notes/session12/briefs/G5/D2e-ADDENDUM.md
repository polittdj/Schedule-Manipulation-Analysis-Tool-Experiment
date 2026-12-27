# D2e ADDENDUM (A178, 2026-12-07) — the rulings and the accepted attack items applied to `D2e.md`, line by line

`D2e.md` is a DRAFT written at d20f393d, before G4 and before Ps. AUTHORITY: LEAD-RULINGS-A178 (R-28, R-31, R-32, R-35, R-36, R-37,
R-39, R-42, R-43, R-46, R-47), then THIS file, then the brief. Read `$B/planR/briefs/_COMMON-R4.txt` (not R3),
`$B/notes/ATK-D2e-RETURN.md`, `$B/notes/G5-CRITIC-RETURN.md` and `$B/notes/Ps-RETURN.md` WHOLE. Head = H5 (the Ps commit the lead
names). Where this file names a brief line, the brief's line is REPLACED; every brief line it does not name STANDS.

## A. What changed under the brief since it was drafted (execute each at H5 before the first edit — QC-3)
A1. G4 is in (Pb): the studio's pager, keys, `pages` / `continued` / `more`, `#lsPrintPages` / `.ls-print-page` (children `[mark,
    host, mark]` — NO source line: ATK-D2e-01), `PageModel.deck`, `deck_blob`. Every "AFTER-G4" line: re-find, print, record.
A2. Ps is in (R-42): `web.onepager_common.timeline_source(doc, made, generator)` / `compare_source(doc, made, generator)` return the
    exports' own line; LODESTAR's export routes hand the actions `NAME` and the clock (`server.py`: `actions.onepager_pptx(st, today,
    text, NAME, made)`; in the action `made = today if prepared is None else prepared`, `doc = onepager_view(st)[0]`). You IMPORT the
    two functions; `web/onepager_common.py`, `web/onepager_actions.py`, `web/onepager.py`, `web/onepager_compare.py` are NOT yours.

## B. R-43 — THE STUDIO'S SOURCE LINE (new work; ATK-D2e-01 was BLOCKING, this unblocks it)
B1. OWNS grows by R-43's grant, for THIS purpose only: `web/static/lodestar_studio.js` and `.css` (touch nothing else Pb built in
    them), and in `web/lodestar_studio.py` a state key `source`. The brief's "NOT yours: `lodestar_studio.js/.css`" is replaced.
B2. `source` = the line the export of the page SHOWN would carry, at EVERY K: Timeline `timeline_source(<the action's own doc>,
    made, NAME)`, Compare `compare_source(<the action's own doc>, made, NAME)` — the very arguments the four export actions take
    (same view, same `made`, same generator). No slide (nothing loaded, nothing inside the window, a waiting page): `None`.
    PROVE IT, red first: the state's `source` == the `source=` CAPTURED at LODESTAR's four export routes for the same session and a
    frozen clock — a schedule, a schedule pair, an Excel list, an Excel pair; K = 1 AND K >= 2; a window set AND none; ONE item; after
    every state-changing route the studio has (the lesson of Ps: `$B/planR/briefs/_COMMON-R4.txt`). The line says the CLOCK's date:
    a mutant "built from the data date" is red by name (R-47 gap 10).
B3. WHERE THE KEY GOES (R-28's pattern): `source` is appended LAST in `/api/state` (after `more`); `tests/lodestar/
    test_lodestar_studio_api.py`'s `STATE_KEYS` gains it (GRANTED, that literal only); `_as_h` in `tests/lodestar/
    test_lodestar_deck_studio.py` pops it BY NAME (GRANTED). Whether `/api/preview` carries it: the sheet's line must be the line of
    the slide the sheets SHOW — find out whether a preview can be on screen at print time, print the answer, and build what makes the
    line true (say which).
B4. THE LINE ON THE SHEET is BUILT BY SCRIPT at print time, on EVERY sheet, K = 1 INCLUDED, beside the two strips, as textContent —
    NO server-rendered element, so the K = 1 DOM census (`H_CENSUS` 594 / 878, `test_one_slide_has_no_pager_and_the_old_dom`) HOLDS;
    a red there is yours to undo, never to re-pin. It prints in its ink on white (`print-color-adjust:exact` where a ground is set);
    tokens only (`test_lodestar_page_hygiene.py` joins MUST HOLD).
B5. BOTH studio print pins are EXTENDED BY NAME, red first (GRANTED, G5-CRITIC gap 4): `tests/lodestar/test_lodestar_studio_browser.
    py::test_print_is_the_slide_alone_marked_on_white_on_one_sheet` and `tests/lodestar/test_lodestar_deck_browser.py::
    test_print_gives_every_page_its_own_marked_sheet` — each sheet's source text == the state's `source`, exactly ONE per sheet.
B6. LAW 1 (G5-CRITIC gap 6): the line's only data is FILE NAMES and counts. A file NAMED with the five marks
    (`Area & "Team" </script><b>'s`) reaches every sheet as text, whole; `b` count == the plain-named file's; no element made.

## C. Lead decisions, as RULED (R-46)
C1. Q-D2e1 GRANTED: `HELP` in `tests/lodestar/test_lodestar_schedule_card.py` (that one literal, one test, red first). The clause
    says "to whole days" — a stage-E line (L-15).
C2. Q-D2e2 default: five painters (screen, print, PPTX via LibreOffice, PDF via poppler, the record restore); POLARIS² excluded
    (R-22) with its premise pinned (T6). BUT (ATK-D2e-03, -12): every CI-RUN test reads print by print-media DOM facts after
    `beforeprint` + the `/Type /Page` regex — never poppler; the LibreOffice / poppler legs run where the tools are present and are
    NAMED local-only; NO test in a CI-collected BROWSER module sits behind a tool skip (CI's browser job fails on any skip). T6, T9,
    T10 and the shape-name counts are never behind a tool skip. T5 → by DOM + regex.
C3. Q-D2e3 WORDS (ATK-D2e-05 REFUTED the default: with driving slack "shown", a mixed pair, a cleared target and target 99 draw NO
    run): BUILD 1's second sentence says a task THAT HAS A VALUE carries it after its LABEL (not "its name": the label holds the
    extras first) — e.g. "The two switches are kept with the slide and its exports; while driving slack is shown, a task that has a
    value carries it after its label on its slide (DS, in working days), with PRIOR's value and the change when the change is
    shown." True at EVERY K (ATK-D2e decision 4: "kept with the slide" is singular at K 3 — make the sentence true for a deck, or
    print why it already is). T2 runs over ATK-05's three no-run states too. The operator may reword: ONE constant.
C4. Q-D2e4 default: the explainers are unchanged.
C5. THE DS GLYPH — OWNS-CHANGE GRANTED on `tests/reports/page_space_painters.py`: the slack key's cell claims ONE `DS` (R-23's twin;
    Pe needs it too), red first, nothing else in that instrument. ATK-D2e-02: T7 / T8 are NOT green by construction — the judge
    must take the marking and the generator the route really writes (`LODESTAR 2.2.0`-style generator strings: print what the
    server route writes and hold THAT).
C6. PINS THAT MOVE is REPLACED (ATK-D2e-04, R-43): H's 18 K = 1 digest literals STAY. `_as_h` undoes YOUR page line by name (two
    constants, as Pb's `NEW_FINE` / `H_FINE`) and pops `source`; no digest literal is re-printed. If any literal must move: STOP.
C7. ATK-D2e-06 — the UNFLAGGED-target variant's totals are its own, by hand: per page `(41, 41, 8, 5)`, `(41, 41, 9, 6)`,
    `(38, 38, 9, 6)` = 120 runs (not 121).
C8. ATK-D2e-07 — the strips are read with spaces AND case folded.
C9. ATK-D2e-08 — the pair builder is a module-level function Pe can import and serve live; `sys.path.insert` for `cc`; run
    `tests/reports/test_onepager_painters_render.py` ALONE (and after a lodestar file) — both green.
C10. ATK-D2e-09 — the Python 3.10 probe runs from a SCRATCH pyz (`build_lodestar.build()` written under your scratch, as Pb did),
    never `PYTHONPATH=<wt>/src` (no `uvicorn` there).
C11. ATK-D2e-10 — T6 goes through POLARIS²'s three upload ROUTES (each `303`, "bad zip", nothing loaded), not `load_compare` alone.
C12. ATK-D2e-11 — LAW 1 on the pair, each painter: an UNSELECTED sentinel column and the undrawn target's name in no painter's
    output; a mutant; and a witness that a SELECTED column IS found (so the search has teeth).
C13. Mutant cap 8 (R-46): the brief's M1-M6 + B2's "data date" mutant + C12's.

## D. Stage-E lines and the regression set (R-47)
D1. NUMBERS: the pair's K = 3, per-page `41/8/5 · 41/9/6 · 39/9/6`, the hand totals 26 / 17 / 121 (flagged) and C7's (unflagged);
    sheets == K on Letter AND A4. R-35 is RECORDED with one printed example — no sentence, no assertion.
D2. LAW 1: the source line on EVERY printed studio sheet == the export's line (B2), both strips per sheet, the five-marks file name
    as text (B6), the sentinel and the undrawn target nowhere (C12); the help and the page line name no task.
D3. MUST HOLD adds: `tests/lodestar/test_lodestar_page_hygiene.py`, `tests/lodestar/test_lodestar_studio_api.py`,
    `tests/web/test_onepager_source.py` (Ps's — you changed none of its subjects), the 14 census files G5-CRITIC ran
    (`$B/notes/G5-CRITIC.md` lists them), `tests/lodestar/test_lodestar_schedule_words.py` WHOLE. If the words census reds on a
    qualname YOU added ("carries a sheet word and is not typed"): the TABLE line for that qualname is GRANTED, on the printed red.
D4. `lodestar_studio.py`, `lodestar_studio.js`, `lodestar_studio.css` are archive members: "REBUILD NEEDED" is expected and named;
    the lead rebuilds the archive, the wheel and the installers at carry-in.

## E. SECOND PASS (R-50; ATK2-D2e attacked A-D on 584fba9b + Ps's diff, 2026-12-07 22:48Z: AMEND (11), buildable). E WINS over A-D.
E1. B3's KEY POSITION FELL: `source` appended LAST reds `test_a_k_slide_list_shows_every_page_and_leaves_nothing_off[4]`
    (`list(state)[-4:] == [*PAGES_KEYS, "regions"]`, not granted: `6 failed, 58 passed`). `source` goes IMMEDIATELY BEFORE `pages`
    (green on the prototype). The HTML boot block (`lsState`) KEEPS `source` (a K = 1 page never fetches `/api/state`); the script
    reads the CURRENT state's `source` at print time, never a copy taken at boot.
E2. THE PREVIEW (B3's question, answered by a printed line: K 1, mid "window" demo, `beforeprint`: the sheet paints 3 items, the
    line says "6 items"): GRANTED `src/schedule_forensics/lodestar/server.py::_preview` ONLY — its answer gains `source`, built by
    the same two functions from the COPY the preview paints (same view, `made`, `NAME`), placed where every pin of the preview's keys
    holds (print the pin); while a preview is on screen the sheets carry the PREVIEW's line, else the state's. Test, red first: print
    mid-preview → each sheet's line == the preview answer's `source` == typed by hand for the previewed window.
E3. B6's FILE NAME: a slash is cut by the name cleaner (`_clean_name('Area & "Team" </script><b>'s.xlsx') -> "script><b>'s.xlsx"`).
    Use `Area & "Team" <b>'s.xlsx` (five marks, no slash); print what the cleaner returns.
E4. B5 (ATK-D2e-13): the K = 1 pin never fires `beforeprint` (`emulate_media alone: src []`) — it passes with the line and without
    it. The extension of BOTH pins fires the print the way `page.pdf()` does (dispatch `beforeprint`, or `page.pdf()` itself), enters
    once by `goto` (the boot block) and once after a state change (the API answer), and asserts the line VISIBLE under print media
    (a box, `display` / `visibility`, ink >= 4.5:1 on white), exactly ONE per sheet, text == the state's `source`.
E5. R-43 WINS over R-37 on the digests: H's 18 literals stay. The brief's OWNS line "the K = 1 digest literals (18 by name)", its
    NUMBERS "and the 18 digests (P7)" and its RETURN "the 18 digests old → new" are DROPPED (→ `_as_h`'s two constants).
E6. BUILD 5 "NO product file but `lodestar_studio.py`; NO new id or class" is replaced by B1 / B4 / E2: three granted files more
    (`lodestar_studio.js`, `.css`, `server.py::_preview`) and ONE new class for the sheet's line (name it; grep `tests/` for it).
    BUILD 4(b)'s "`pdftotext` per sheet" → C2 (DOM + `/Type /Page`; poppler leg local-only). M5 patches YOUR line builder.
E7. "T7-T10 GREEN by construction" FELL (ATK-D2e-02) and each needs teeth: T8 a mutant (the PDF writer drops `% Done mark` on
    pages >= 2 → red by leg and slide); T10 asserts the per-page counts BY HAND (`[41, 41, 39]` items; a deck split 40/41/40 is red),
    not `K >= 2` and totals alone.
E8. B2's fixtures (the lesson of Ps): the window LEAVES ITEMS OFF and the data date DIFFERS from the clock in every `source` test;
    mutants "the whole list" and "the data date" red by name at K = 1 AND on a deck.
E9. More mutants ATK2 printed as survivors: the print rule for the line removed (in the DOM, not printed); the boot block without
    `source` (or the script caching it); the line written by `innerHTML`. Mutant cap 12 (R-46's 8 + E7's + these three).
E10. NO new `.catch(` in `lodestar_studio.js` (`tests/web/test_terminal_catch_conflations.py` counts `== 27` over every static
    `.js`) and no new static file.
E11. RECORD for stage E (in your RETURN, no assertion): a schedule pair's printed line says "121 rows" and ONE item reads "1 items"
    (H's export words, frozen); the line's date is the clock's at the LAST state answer (a page left open past midnight).

## LAST. THIRD PASS (R-52, 23:30Z) — WINS over everything above in this file
Read `$B/notes/ATK2-D2e-AMENDMENTS.md` WHOLE: the second attack's amendment strings, verbatim, with exact replacement texts — each is
ACCEPTED wherever it does not contradict R-49 / R-50 / R-52. Read R-52 in LEAD-RULINGS-A178.md and `$B/notes/G5-CRITIC2-RETURN.md`:
the gaps that name D2e are yours. Your RETURN gives `file::test` (or "RECORD") for each line of `$B/planR/STAGE-E-G5.md` that names D2e.
