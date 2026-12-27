# SRC-RV RETURN — the re-verify (Fable 5.2) of SRC-FIX, the last src loop before the byte freeze

Session 20 (lead A186), 2026-12-18 09:08Z-10:27Z. $B = /tmp/claude-0/s/633146967856/scratchpad/build. T = $B/wt/R34.
Nothing in T was edited (0 files in T newer than my start; `git status --short` 21 lines before and after), nothing committed
or pushed, T's archive not rebuilt, /home/user/b738 read only. My trees: $B/mut/SRC-RV/{P0 = git archive 0b4dac7, TB = P0 +
R34-final (the tree BEFORE this loop), TF = P0 + FREEZE, M = mutant copy, PZ = copy with the archive rebuilt}. Instruments
(mine): $B/runs/SRC-RV/instr/; outputs: $B/runs/SRC-RV/. Notes: $B/notes/SRC-RV.md. Every in-process run printed MODULE.
A lead pytest (pid 29728, /home/user/b738) ran beside my runs: not mine, not touched.

## VERDICT
**0 PRODUCT. The seven items hold as built (A, B, C, D as narrowed by R-196 / R-197, E, F, G). 3 TEETH (one of them a
survivor of a NUMBERS guard that is reachable on tracked files: the lead rules), 1 TEXT (already disclosed), 4 NOTES.**
Every src hunk belongs to an item A-G. 0b4dac7 + FREEZE-on-0b4dac7.patch == T. The fix for T-1 … T-3 is tests only: no src
byte moves, so the freeze can stand.

## 0. Identity
`git archive 0b4dac7` + `git apply --binary FREEZE-on-0b4dac7.patch` (sha256 118c62a1…ec4203) vs T's `ls-files -c` +
`-o --exclude-standard`: lists equal (3,826), **compared=3826 differ=0**, executable bit 0 differ (identity.txt); re-run at
the end: the same. Red first: TB vs T differs in 13 files (7 src, 6 tests) — the loop's whole diff (loop_src.diff 364 lines,
loop_tests.diff 740 lines, both read whole).

## 1. Hunks -> items (none outside A-G)
schedule_read.duration_day = A · lodestar_studio.js addDays, lodestar_slide.js utcDay / days = B · onepager._read_sheet = C ·
onepager_compare `import re`, `_DAY_SUFFIX`, extras_headers = D · onepager `ROUND_HALF_UP` import, shade_shows = F ·
onepager slides_note / _Engine.windowed / _Pager.draw / _timeline / _window_notes / onepager_tableset, onepager_compare._compare
= G (E-12-F4, E-13-X1) · docstrings OnePagerItem, lodestar_schedule._shading (E-09-F1), subtitle_for (re-wrap), the
mpp_bridge comment (E-08-T3) = G text. AST with docstrings blanked (ast_eq.txt; red first on a one-token edit): mpp_bridge
EQUAL, lodestar_schedule EQUAL; the only defs that differ are the behaviour items above (OnePagerItem and subtitle_for are not
among them: docstring only).

## 2. A — a day too long to round (P1)
- In-process, every door (a_doors.py): **288 values, 82 digit lengths from 1 to 4,300, 25,056 requests: 0 HTTP 500, 0
  headings wrong, 0 files not loaded** (a_doors_T.log). Heading oracle = Fraction (v / 60 half up to two decimals) below 6e27,
  no day from 6e27. Doors: form + JSON mapping (Timeline, Compare), script / no-script upload onto a slot showing Duration,
  Total Slack, Work, Compare CURRENT and PRIOR starting from the other slot's fields, restore of its own decks, swap, undo x2,
  redo, 11 GET routes x4. Red first on TB (every 3rd value): **522 x 500**, 58 of 96 values; first value with a 500 = 6e27.
- Doors a_doors did not drive (a_more.py: target, both slack switches by form and JSON, data date, window, a link, preview,
  swap, six restores; a long day in one or both slots): T 2,064 requests 0 x 500; TB 54 x 500; 0b4dac7 0.
- The archive as a program (rebuilt in PZ: 2,002,708 bytes, 60 members, byte-equal to SRC-FIX's rebuild; members == T's src
  but the builder's own web/__init__.py): 12 values x 38 requests, **3.13.18 `-I` and 3.10.20 `-I`: 0 x 500, stderr 0 bytes,
  the two outputs `diff`-empty** (arch/T_313.txt, T_310.txt). Red first, the pre-loop archive (V2's TC, src == TB): 36 x 500.
- Ordinary files: duration_day for every field key of the 72 tracked schedules (3,985 keys, 690 naming a day: 676 "d = 8 h",
  14 "d = 10 h"): TB == T byte for byte (a_headings_*.txt); and LAW 2 below with three duration extras chosen.
- Odd spellings (0, -480, 480.5, abc, empty, " 480 ", +480, 4e2, Arabic-Indic digits, 4,301 digits): no 500, TB == T.

## 3. B — the scrubber's dates (P2; NUMBERS), chromium 158.0.8127.88
Census (b_census.txt): the five served scripts construct a Date at TWO places only (lodestar_slide.js:486,
lodestar_studio.js:607), both `new Date(0)` + `setUTCFullYear`; no `Date.UTC`, `Date.parse`, `new Date(y, …)`; no inline script.
b_scrub.py, 11 slides (years 0002, 0050, 0099, 0100, 0150, 1985, 2026, 9998 + crossings 0049/0050, 0099/0100, leap 0004):
| check | T | TB (red first) |
| --- | --- | --- |
| the whole slider walked by keys, the date box at every step vs Python's calendar | 786 steps, 0 wrong (+1 artefact of mine, N-4) | 394 wrong |
| keyboard commits (first, middle, last-1, last day): `state.onepager_today` | 44, 0 wrong | 24 wrong |
| the server's words after a commit (subtitle "data date <iso>", state JSON dataDate) | 33, 0 wrong | 18 wrong |
| the script's red line (moveDataDate, a real input event) vs the SERVER's x for that date (/api/preview) | 66, 0 wrong | 6 wrong |
| LSSlide.days vs Python (year pairs, leap, across 0002 … 9998) | 65, 0 wrong | 14 wrong |
| the Show-me demos' spoken dates (datadate, window) on 0050, 0099/0100, 2026 | 21, 0 wrong | 14 wrong |
0 page errors on either tree.

## 4. F — shade_shows (E-10-F1; NUMBERS) and LAW 2
- f_arith.py (integers / Fraction, never repr): bars 1..3,000 days, every k: **4,504,500 (days, k) pairs = 9,018,011,000
  decisions over cuts 0..days+1: old != new 0, new != exact oracle 0, oracle != k 0.**
- f_real.py, the REAL shade_shows of each tree, 40,909,089 decisions each: on-grid (days 1..3,000, cuts k-1, k, k+1; days
  1..400, every cut) 34,825,701 decisions **TB == T byte for byte**, both == oracle. Off-grid: all 34,436 exact ties j x days
  = …500000 (mod 10^6) and every three-decimal part x days 1..3,000: **T 0 wrong of 6,083,388; TB 1,497 wrong** (1,068 + 429),
  every one False on TB -> True on T (a tie a day low).
- Through the real restore door (f_door.py: a deck's record rewritten to an off-grid part, window from day 14 of a 25-day
  bar): T agrees with the hand arithmetic for 0.52, 0.58, 0.54, 0.57, 0.62, 0.56, 0.6 (span and legend entry); TB disagrees
  at 0.58.
- **LAW 2** (law2_run.py / law2_cmp.py; my own mapping injection): 72 tracked schedules x 2 mappings = 144 uploads, 33,937
  mapped items, 6 states x {state JSON, pptx by member, pdf, xlsx by member} = 3,456 pairs TB vs T, every status 200:
  | state | json | pptx | pdf | xlsx |
  | --- | --- | --- | --- | --- |
  | Timeline, no extra / 3 duration extras, NO window | 288 / 288 identical | 288 / 288 | 288 / 288 | 288 / 288 |
  | Compare (file vs itself, 3 extras both sides), NO window | 144 / 144 | 144 / 144 | 144 / 144 | 144 / 144 |
  | Timeline, window | 104 identical, 40 differ (K >= 2: the sentence) | 144 / 144 | 144 / 144 | 144 differ in ONE member (Notes) |
  | Compare, window | 100 identical, 44 differ (K >= 2: the sentence) | 144 / 144 | 144 / 144 | 100 identical, 44 differ in one member |
  | Compare, CURRENT alone chooses the extras (item D) | 144 differ | 144 / 144 | 144 / 144 | 144 differ in one member |
  Every difference is ONLY a ruled wording: T's bytes with the new words put back == TB's bytes (member by member; item D's
  member also carries the re-headed column's width, 26 -> 16). **UNEXPLAINED 0; no slide count moved.**
- DD's census (census_dd.py.txt, copied unchanged, label DD-build-T, private TMPDIR) on T: `diff` against the committed
  census_dd-T.txt over its 75 lines EMPTY; DIGEST 3b43c048…2ef.

## 5. C, D, G as SHOWN (render / route)
- C (c_lists.py): 91 tracked .xlsx dropped on the Timeline: items, notes, problems identical TB == T (32 carry notes). A
  sweep of 80 C / D cell forms x years 2026, 9998, 9999 x 2 layouts: items and problems equal; the ONLY notes that left are
  those of rows skipped for their date (9998: 1, 9999: 10); the order of the rest kept; 0 x 500.
- D (d_render.py, GET /onepager-compare + the workbook through openpyxl): PRIOR choosing nothing, CURRENT on 10 h / 8.33 h /
  7.75 h: `Prior Duration` over a column with NO value on the page and in the workbook, `Current Duration (d = 10 h)` with
  `7.6 d`; `Prior Effort (Duration1)` / `Current Effort (Duration1) (d = 7.75 h)`; both choosing: `Prior Duration (d = 8 h)`
  9.5 d / `Current Duration (d = 10 h)` 7.6 d; restored from its own deck: headings EQUAL. TB -> T differs in exactly those 4
  headings.
- G E-12-F4 (g_page.py, served HTML and the DOM in chromium, a visible element): under a window T shows "This schedule needs
  2 slides … every flagged task not wholly outside the date window is drawn once." (Compare: "every compared task not wholly
  …"); with no window the old sentence, unchanged; TB under the same window shows the old sentence.
- G truth (g_truth.py over T's 288 windowed states): K >= 2 (40 + 44): the sentence is page 1's first note and once in the
  workbook's Notes, every item on exactly ONE slide; Timeline 144 / 144: items drawn == items drawn with no window - N; the
  Notes sentence says N, exactly N "left off (outside the window)" lines follow, the One-Pager items table holds rows(no
  window) - N and none of the N named. 0 wrong.
- Comments / docstrings by execution: E-08-T3's comment (PATH `<base>/link/../bin` -> candidate `<base>/bin/java`, which does
  not exist; `_examine`: "… can be changed by another user of this computer, so it was not run"; nothing run); E-09-F1
  (`….0000009` -> `:00`, `….9999999` -> `.999999`); shade_shows' docstring (1 / 1,500,001 -> 1e-06 -> day 2; a slide spans
  3,651,328 days).

## 6. E + mutants (mut.py; M restored and filecmp'd after each; baseline on M == T: four witness modules 156 passed,
progress_layout 113, deck_exports 32, deck_studio 13, schedule_card 24, scrub_years_browser 11)
- **V2's twelve (T1-T6): m01, m10a, m10b, m10c, m10d, m12a, m13, m26, m30a, m30b, m30c, m32 — 12 / 12 RED BY NAME** (mut_E2.out).
- **V1's seven: N8b, N15b, N15c, N15d, N14c, N13b, N12b — 7 / 7 RED BY NAME** (start-alone / finish-alone / each slot / the
  prior slot then swap / a Compare record's data date / the Compare preview; mut_E1.out).
- Mine, 31: **27 RED** — A 4 / 4 (narrow except, a day named anyway, the last day that rounds lost, an ordinary day lost);
  B 4 / 4 (the year put back after Date.UTC [years-0099-0100], the slide's old rule, addDays' old rule below 50, and 50-99);
  C 3 of 4; D 3 of 5; F 7 of 8 (half-down, >=, ceiling, floor, the binary value, the float product, two places — the last
  only in the wider battery: progress_oracle [0.625-of-4-days-cut-2]); G 6 / 6 (rvG6, the default words, in
  test_onepager_log_counts). **4 survive**: T-1, T-2, T-3 below and rvD3 (the suffix not anchored — dismissed as V1 dismissed
  its twin F10b: it differs only for a label that itself holds " (d = N h)" before its end).

## 7. LAW 1, statics, anti-weakening
- On T, each whole and alone: test_lodestar_print_guard_browser.py **182 passed**; test_lodestar_print_sheets_browser.py
  **18 passed** (law1/*.log).
- On T: ruff 0.16.9 `check .` "All checks passed!", `format --check .` "2596 files already formatted"; mypy 2.3.1 and 2.5.0
  (its venv) "Success: no issues found in 195 source files"; bandit rc 0; node --check every static .js rc 0.
- On T: test_precommit_blocklist + test_round_site_ledger + test_standing_rules 189 passed; the pre-commit hook over the
  freeze's 21 files (a private index) exit 0; browser census guard 5 passed (the new module launches through the resolver).
- In PZ (archive rebuilt): test_lodestar_pyz + test_lodestar_py310, LODESTAR_PYTHON310 set: 59 passed.
- Anti-weakening (antiweak.txt): no test deleted, none with fewer asserts (asserts 545 -> 608 over the five files); 5 removed
  lines = 1 import re-wrap + 4 pinned strings in THREE re-pins, each with "RE-PINNED BY NAME" and the old pin kept as a
  comment. LEAD NOTES confirmed: test_onepager_deck_exports.py::test_the_workbooks_notes_take_no_page_note_but_the_k_slides_sentence,
  ::test_a_one_slide_deck_s_workbook_takes_no_page_note, test_lodestar_deck_studio.py SENTENCE["ssi-window"].

## FINDINGS
- **T-1 TEETH — NUMBERS guard survivor, reachable on tracked files (the lead rules).** rvF5b: `Decimal(repr(round(part,
  3)))` in shade_shows SURVIVES progress_layout + progress_oracle + deck_exports + 11 more modules (937 passed, mut_Y.out). The
  committed witnesses use bars of 3 to 25 days, where three places are enough. Reach: of the 1,146 tasks the reader shades in
  part in the 72 tracked schedules, 34 (Large Test File family; bars up to 2,762 days) get a done day one off, so a window
  whose first day is that day flips span and legend. T itself is right (§4). Pre-existing gap (the float line had it too),
  not created by the loop.
- **T-2 TEETH.** rvD5 (`_DAY_SUFFIX` taking one decimal only) survives compare_headings + 7 modules (808 passed): item D is
  witnessed at 10 h and 7.5 h, never at a two-decimal day. T is right (8.33, 7.75 rendered).
- **T-3 TEETH (low).** rvC1 (the row's "read as" note AFTER its "dates swapped" note) survives 819 + 199 tests: a row can earn
  both (C `3/9/2026 - 3/1/2026`, D `3/1/2026`), their order is pinned nowhere. T keeps TB's order.
- PROPOSED witnesses for all three (instr/test_rv_proposed.py; run in the copy only): 6 passed on T's bytes; RED BY NAME on
  rvF5b (4 cases), on a five-place cut (the 999,999-day case), on rvD5, on rvC1 (mut_P2.out). Not ruff-clean as written (a
  fixer folds each into its own module).
- **X-1 TEXT (SRC-FIX disclosed it).** With a window that leaves nothing off, the Timeline workbook says "0 item(s) wholly
  outside it left off the slide and off this workbook's One-Pager items table — each is named below" (2 of my 144).
- N-1 NOTE. The K-slides sentence stands on the page and in the workbook's Notes only: all 576 windowed pptx / pdf are
  byte-identical to the tree before the loop.
- N-2 NOTE. Item D strips by the label's WORDS (the reports layer holds labels only). A crafted file whose text field is
  named `Text2 (d = 5 h)` (no alias) is headed `Prior Text2` over the empty column beside `Current Text2 (d = 5 h)`
  (d_hostile.txt). No MS Project file writes such a name; R3's twin regex has had the same property since R3.
- N-3 NOTE. SRC-FIX's RETURN was re-measured with other instruments and nothing in it was contradicted.
- N-4 NOTE (my instrument). Home on a slider already at 0 fires no event, so on the 9998 slide the box keeps the committed
  2026-09-30: 1 false "wrong" of 786, the same on TB.

## FOR THE LEAD
1. T-1: ADR-0564 reopens the stage for a survivor of a numbers guard. The remedy is one parametrized test (proposed, proven):
   no src byte, so the freeze and the cut can stand. Rule: add it now (with T-2, T-3 riding), or carry all three to stage E.
2. Lead notes: the three by-name re-pins above.

## UNVERIFIED
- The full suite on T (I ran the modules named here; CI is the judge). Windows / macOS; Python 3.11 / 3.12.
- B in Firefox / Safari (chromium 158 only).
- POLARIS's own pages: C, the two G sentences and D reach it through shared functions; driven at LODESTAR's doors only.
- The operator's own files.
