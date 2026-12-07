# Pj ADDENDUM (A178, 2026-12-07) — the rulings and the accepted attack items applied to `Pj.md`, line by line

`Pj.md` is a DRAFT written at d20f393d, before G4 and before Ps. AUTHORITY: LEAD-RULINGS-A178 (R-33, R-34, R-36, R-39, R-42, R-44,
R-45, R-47), then THIS file, then the brief. Read `$B/planR/briefs/_COMMON-R4.txt` (not R3), `$B/notes/ATK-Pj-RETURN.md`,
`$B/notes/G5-CRITIC-RETURN.md` and `$B/notes/Ps-RETURN.md` WHOLE. Head = H5 (the Ps commit the lead names). Where this file names a
brief line, the brief's line is REPLACED; every brief line it does not name STANDS.

## A. What changed under the brief since it was drafted (execute each at H5 before the first edit — QC-3)
A1. G4 is in: `#opPages` / `#opcPages` (the whole deck JSON, K >= 2 only), `#opData` / `#opcData` = page 1, `#opDeckNote` /
    `#opcDeckNote`, `links_list(…, slides=)`. Every "AFTER-G4" line of the brief: re-find, print, record.
A2. Ps is in: `#opHost` / `#opcHost` carry `data-source="…"` at EVERY K — the exports' own source line (`timeline_source` /
    `compare_source`, the CLOCK's date, `PAGE_GENERATOR`), html-escaped by the server. The script reads `host.dataset.source`.
    You own NO `web/onepager*.py`: a server word you find missing is `OWNS-CHANGE REQUESTED`, never an edit.
A3. `tests/web/test_onepager_source.py` (Ps's) and `tests/web/test_onepager_deck_page.py` (Pq's) are MUST HOLD, not yours.

## B. Lead decisions, as RULED (the brief's "LEAD DECISIONS" defaults are replaced where they differ)
B1. Q-Pj1 REVERSED (R-44): a sheet's source line is `host.dataset.source` of the page's host, written as textContent — NOT the
    `.prov-chip`'s text. BUILD 5's "(Q-Pj1: the `.prov-chip`'s textContent)" → the host's `data-source`. If the attribute is absent
    or empty the sheet carries NO source line and the builder says so by a test of that state (never an invented line).
B2. Q-Pj2 (R-44): ONE MARKED SHEET PER SLIDE AT EVERY K, K = 1 INCLUDED. COST, recorded for the operator in your RETURN: the page's
    notes, link list and table no longer print (the exports and ▦ DATA carry them); a Compare page that printed 5-7 sheets prints 1.
B3. Q-Pj5 (R-44): LANDSCAPE sheets (ATK-Pj-10 measured `792 x 612` in this Chromium — re-find how in `$B/notes/ATK-Pj.md` and
    print your own line). The rule must not turn any OTHER page of POLARIS² landscape: prove it on one page that is not a One-Pager
    (its `page.pdf` sheet stays portrait) — `app.css` is shared.
B4. Q-Pj3 (R-45, ATK-Pj-01) ONE-SHOT: on `submit` of the page's `/title`, `/window`, `/today` and `/links` forms, store the integer
    `at` ONLY (sessionStorage, per path); boot reads it, REMOVES it, clamps it to K − 1; ANY other arrival (plain reload, Clear,
    upload, example, a link followed) shows slide 1. BUILD 6 and T7 are replaced by this; T7 also proves "plain reload → slide 1" and
    "the same list uploaded again → slide 1" (ATK-Pj-01's two refuting lines).
B5. Q-Pj4 default STANDS: the pager right after the chart frame; in full screen the pager is covered and the keys page; full screen
    is left by ✕ (ATK-Pj-10: Escape stays) — find `.cf-btn` by `aria-label`.
B6. KEYS (R-36 + R-45, ATK-Pj-06): ← / → do NOT page while `.cf-scroll` overflows sideways (a zoomed slide pans, as at H). T3 adds
    that case (zoom until it overflows; → pans, pages nothing; zoom back; → pages).
B7. R-33: `#opDeckNote` / `#opcDeckNote` are REMOVED when the pager is built, and only then (a blob that fails to parse keeps the note).
B8. R-31: every word true at every K; R-22 stands (no span, mark, run or progress legend on POLARIS²).

## C. Accepted attack items (each REPLACES the brief's line it names)
C1. ATK-Pj-02 + G5-CRITIC gap 7 — T6 is read WITHOUT poppler (CI's browser job has none and FAILS on a skip): dispatch `beforeprint`
    TWICE (the builder is idempotent: still K sheets), `emulate_media(media="print")`, DOM facts per `.op-print-page` (two strips'
    text == the page's `.cui-banner` text == `_cui_marking`'s; ONE source line whose text == the host's `data-source` as SERVED —
    read the attribute from the response bytes, not from the DOM you built), sheets counted by the `/Type /Page` regex on
    `page.pdf()` bytes, Letter AND A4; after `afterprint` no `#opPrintPages`, no `op-paged`. poppler / `pdftotext` only in a probe.
C2. ATK-Pj-03 — the strips print in their ink: `print-color-adjust:exact` (and `-webkit-`) on the sheets' strips; T6 asserts the
    computed style, and a mutant without it is red by name.
C3. ATK-Pj-04 — `test_onepager_page_space_browser.py`: the lower-ink mutant `var(--panel)`-5 is planted on SLIDE 2 (the page that
    draws lane 5) and ADDED beside the standing `("daylight", "dense", "var(--ink)", 4)` — which STAYS; `test_every_text_inside_a_
    bar…` walks every page. "ONLY R-34's three" → R-34's three plus this one, each red first, re-pinned by name.
C4. ATK-Pj-05 — page k's Expect is built as `deck_oracle._page_expect` builds it (a continued swimlane's name as PAINTED), never
    `_page_one` "as is".
C5. ATK-Pj-07 — T1's census is taken on a SECOND GET in a fresh context with no pointer move (the one-shot "Loaded…" notice and
    `.cf-tip` are not part of it); the literal is printed at H5 with H5's scripts.
C6. ATK-Pj-08 — sessions are served by `create_app(pop.session(case))`, one per case (never `_open`'s upload-only path).
C7. ATK-Pj-11 — the print hosts carry NO `.chart-host` (chartframe must not frame them) and are built off-screen as the studio builds
    its sheets; BUILD 1's "no listener at K = 1" is replaced by: at K = 1 nothing on SCREEN changes (T1) and the only listeners added
    are `beforeprint` / `afterprint` (B2). Two more mutants: T5's twin (a page painted with page 1's links) and T9's twin (a name
    written by `innerHTML`).
C8. G5-CRITIC gap 6 — T9 ALSO loads a list whose FILE is NAMED with the five marks: the sheet's source line shows the name whole as
    text, `b` count unchanged, on K = 1 and K >= 2.
C9. G5-CRITIC gap 9 (R-45) — `test_onepager_page_space_browser.py` paints EVERY page of the K >= 2 decks of `_population` (44
    timeline + 64 compare) through the pager. Measure the file's run time at H5 FIRST and print it; if your file passes 2x that,
    paint every 4th deck and LIST the rest in your RETURN for Pe (by case id).
C10. Mutant cap 7 (R-45): the brief's M1-M5 + C7's two. C2's mutant may replace M5 if the cap binds — say which you dropped.

## D. Stage-E lines and the regression set (R-47)
D1. NUMBERS: the pager's K == the K of the page's headline sentence ("… on K slides"), asserted; "Slide k of K"; sheets == K on
    Letter AND A4 (K = 1 → 1). R-35 (a continued swimlane's change summary counts the WHOLE swimlane) is RECORDED per slide in your
    RETURN with one printed example — no sentence, no assertion.
D2. LAW 1: both strips and the source line on EVERY sheet at EVERY K; the sentinel in no byte of the DOM or of `page.pdf()`'s text
    layer (the bytes, searched without poppler: say how — UNVERIFIED if you cannot); `sessionStorage` holds ONE integer.
D3. MUST HOLD adds: `tests/web/test_onepager_deck_page.py`, `tests/web/test_onepager_source.py`, the 14 census files G5-CRITIC ran
    (`$B/notes/G5-CRITIC.md` lists them), `tests/web/test_print_noprint.py`.

## E. Words (the operator may reword; counts only)
"Slide k of K", "Previous slide", "Next slide", "Slides" — as the brief. If the studio's pager (Pb) says the same thing in other
words, print both and say so in your RETURN: the operator rules on one wording for both programs.

## F. SECOND PASS (R-49; ATK2-Pj attacked A-E on 584fba9b + Ps's diff, 2026-12-07 22:46Z: AMEND, nothing blocking). F WINS over A-E.
F1. C8 / T9's FILE NAME: a slash is cut by the server's name cleaner (`source_name('Area & "Team" </script><b>'s.xlsx') ->
    "script><b>'s.xlsx"`). The file is named with the five marks and NO slash: `Area & "Team" <b>'s.xlsx`. Print what the cleaner
    returns for it; the sheet's line shows that name whole, as text. (The task / swimlane MARKS keep `</script>`.)
F2. LANDSCAPE IS ASSERTED (R-44 had a build line and no test): T6 reads every sheet's `/MediaBox` from `page.pdf()` bytes — width >
    height, Letter AND A4 — and a mutant "portrait sheets" is red by name. The rule ATK-Pj measured is in
    `$B/scratch/ATK-Pj/probes/b3_print.py` (:63). `/help` and `/` stay portrait (asserted on one of them).
F3. D1 "pager K == headline K" holds for the TIMELINE only (its headline says "on K slides", R-27). COMPARE's headline has no slide
    count (printed: `compare-068 K 3 … headline 'on K slides': None`): there the pager's K == `#opcPages`'s `pages.length` == the K of
    the painted subtitle's "slide k of K".
F4. BUILD 5's "Built VISIBLE … `#opPrintPages{display:none}` / `display:block`" is DROPPED: C7 wins — the sheets are built off-screen
    and LAID OUT, as the studio builds its own (read `lodestar_studio.css`'s rule for `#lsPrintPages`; a `display:none` host measures
    nothing).
F5. T6's "reset `emulate_media(media=None)`" changes nothing in Python Playwright: use the call that works and print its proof.
F6. D2 as written cannot be done: chromium's PDF text is font-encoded (`Controlled` / the file name / a swimlane: `0 0 0` in the raw
    and inflated bytes while the text is on the sheet). The sentinel and the marks are judged on the print-media DOM (`textContent`
    AND `outerHTML` of `#opPrintPages`, after `beforeprint`) in the CI-run test; the PDF text layer is read by poppler in a PROBE
    only (local, printed in your RETURN, named local-only).
F7. D2 "sessionStorage holds ONE integer" is replaced: at document start of the arrival (an init script reads it BEFORE the page's
    scripts run) storage holds exactly ONE key of this page whose value is an integer string; after boot it holds none — also when
    the arrival draws no slide (a window that holds nothing): the key is removed at script start, not when a deck boots.
F8. LAW 1 tests the first pass missed (each a surviving mutant ATK2 printed):
    (a) the strips carry `data-no-i18n`: with the language set to Spanish the sheet's strips still say the page's own banner text;
    (b) an UNCLASSIFIED session's sheets carry THAT session's banner text (the marking is read, never a literal);
    (c) T6 includes a K = 1 COMPARE (one marked landscape sheet, not H's whole-page print);
    (d) the source line prints in an ink that reads on white in EVERY theme (console's `var(--ink)` is 1.17:1 on white): computed
        contrast >= 4.5:1 under print media, four themes.
F9. T7 reads the PAINTED keys (== page k's), not the label alone, and proves the clamp (a stored `at` >= K lands on K − 1).
F10. B7 has a test: a deck blob that fails to parse (a `page.route` rewrite) keeps the note, builds no pager, paints `#opData`.
F11. C9 says what is JUDGED: every painted page through `dom_scene` (problems == []), and over a deck the union of painted items ==
    the case's rows, each once.
F12. The brief's P4 grep now prints `static/lodestar_studio.js` (exit 0): expected (the studio binds the keys; POLARIS²'s pages do
    not load that file) — print which scripts the two pages load.
F13. CROSS-STAGE 3: at H5 the studio's sheets have NO source line (D2e builds it beside you): the studio is the pattern for the
    strips and the sheets only.
F14. RETURN: <= 60 lines in `$B/notes/Pj-RETURN.md`; lists (case ids, P-lines) go in `$B/notes/Pj.md` and the RETURN names the section.
F15. Mutant cap 10 (R-45's 7 + F2's, F7's, F8a's). NO new `.catch(` and NO new static file (`test_terminal_catch_conflations.py`
    counts `== 27` over every static `.js`; D2e edits a script beside you).
F16. RECORD (not yours to fix): the sitewide control census loads `/onepager` empty, so `opPagePrev` / `opPageNext` are censused
    nowhere — say so in your RETURN for Pe.

## LAST. THIRD PASS (R-52, 23:30Z) — WINS over everything above in this file
Read `$B/notes/ATK2-Pj-AMENDMENTS.md` WHOLE: the second attack's amendment strings, verbatim, with exact replacement texts — each is
ACCEPTED wherever it does not contradict R-49 / R-50 / R-52. Read R-52 in LEAD-RULINGS-A178.md and `$B/notes/G5-CRITIC2-RETURN.md`:
the gaps that name Pj are yours. Your RETURN gives `file::test` (or "RECORD") for each line of `$B/planR/STAGE-E-G5.md` that names Pj.
