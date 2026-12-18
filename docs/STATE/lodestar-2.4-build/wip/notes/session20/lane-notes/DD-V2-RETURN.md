# DD-V2 RETURN — DD's SECOND verifier (NUMBERS + LAW 1), Fable 5.2, session 20 (lead A186). 2026-12-18 00:38Z-01:54Z (`date -u`)

T = /tmp/claude-0/s/633146967856/scratchpad/build/wt/DD (f197e16 + the DD build + DD-FIX1's tests + DD-FIX2's E8 words).
Nothing tracked edited, nothing committed or pushed; LODESTAR.pyz not rebuilt in T. T before == after: `git status --short`
18 lines, private-index `add -A` tree a8d19f9500fe352f8caeee199c20db927c16c014 (the tree DD-RV1 recorded).
Notes: /tmp/claude-0/s/633146967856/scratchpad/build/notes/DD-V2.md (plan written 00:41Z BEFORE any other DD note was opened).
Probes: /tmp/claude-0/s/633146967856/scratchpad/build/runs/DD-V2/p/ (h.py harness, p2 … p16, mut.py, chain.sh, gate.sh).
Logs: /tmp/claude-0/s/633146967856/scratchpad/build/runs/DD-V2/ (p*.out, census/, mut/CHAIN.txt, gate/GATE.txt).
Mutants: /tmp/claude-0/s/633146967856/scratchpad/build/mut/DD-V2/<name>/ (copies; one change each). Every run printed its IMPORT path.

STATUS: 0 PRODUCT. The requirement (R-178) HOLDS on T by independent oracles. 4 TEETH (T-1, T-2, T-4 on the NUMBERS seam —
my mutants survive every committed test; T-3 a words gate), 1 TEXT, NOTES. T-1 REFUTES a ruled equivalence (R-189).

## What holds (each executed; my own instruments, each shown RED on a mutant)
1. THE DRAWN DATE vs AN INDEPENDENT ORACLE, whole population (p2.out). Population = every tracked .mpp + every tracked
   .xml / .xml.gz whose root is MSPDI = 72 (29 + 43). Oracle = the file's own `<StatusDate>` by ElementTree (the .mpp through
   the vendored converter run by my own subprocess) — never the reader. Through the LIVE server (HTTP, clock 2026-09-01):
   /api/state, the layout's red line with its x RECOMPUTED BY HAND from the axis, the caption, the takeaway's words, the
   pptx legend on every slide, the record, the PDF; then typed (+11 d), cleared; then Compare (PRIOR = LTF, CURRENT = the
   file): date, legend, record, the alert predicted by the oracle, typed, Swap.
   `TOTAL {'files': 72, 'with_status': 67, 'none': 5, 'alerts_expected': 3, 'alerts_seen': 3}`; the 14 mismatches printed are
   three checks of MINE that were wrong, each explained (p6.py): a task's own date equal to the status date (8), prepared ==
   data date so the subtitle says it once (5), a date outside the plotted window "is not drawn" (1). Teeth: on mutant X4b
   TP2_Bridge goes red on 10 checks by name.
2. EDGE TEXTS (p3.out), 23 StatusDate spellings on LTF: 00:00:00, 23:59:59, date-only, Z, -08:00, +14:00, .123, a leap day ->
   the text's calendar date; absent / empty / unreadable / pre-1985 -> the computer's date; 1985, 2019, 2031, 9998, 9999-03-01,
   9999-12-31 -> drawn, no 500 on 5 routes; two elements -> the first.
3. RECORD ROUND TRIP, whole population (p10.out): 72 files x 2 pages x (pptx, pdf, xlsx, Title-only) into a fresh session:
   `TOTAL {'files': 72, 'restores': 576, 'ok': 576, 'reexport_same': 432, 'reexport_checked': 432, 'bad': 0}` — the oracle's
   date (or the clock), said in the toast; PRIOR gets no date back; no alert; the re-export byte-identical.
4. THE CENSUS (R-180 F4), the committed census_dd.py (== .py.txt, sha256 b6d9fae2d09595da…), run by me on T (329 s) and on
   pristine f197e16 with the status date typed (288 s): both IDENTICAL to the committed outputs; TOTAL files 72 / status 67 /
   differ 0 / shaded 10375 / named 274 / K_moves exactly Hard_File.mpp + golden Hard_File 2 -> 1; DIGEST 3b43c04825fb6117…
   on both. Its status column vs my ElementTree oracle: 72 of 72.
5. R-178 (p8.out, 92 checks, 0 bad; the same 92 on the archive REBUILT IN A COPY under `python3.10 -I`): typed first then
   load; typed == the status date; undo / redo; the form and /api doors; refused values keep what stood; previews; a slot
   replaced under a typed date; the alert under a typed date (words without "The data date follows"), not on the Timeline,
   gone after Swap, back after Swap back; Excel / no-status CURRENT -> the clock, the key gone; the clock moved a day (a
   status page and a typed page stay, a no-status page moves); the real clock; restores into a typed session and of typed
   exports. RANDOM WALK vs a hand model (p11): 3 seeds x 300 ops x 2 pages x 4 facts, BAD 0 (red on X26, X17, X4a).
   Launch tile, 11 slot combinations (p12): BAD 0. Compare red line by hand on every page of 4 decks (p13): BAD 0.
   The API ANSWERS the studio repaints from (p16): 18 of 18 (red on Z2a). The clear button / key per page (p15): BAD 0.
6. LAW 1 by DIFFERENTIAL (p7.out; 3.10 == 3.13 line for line): sessions that differ only in the PRIOR's `<StatusDate>` (two
   sentinels, removed, and a REVERSED pair): Compare pptx / pdf / xlsx byte-identical, the sentinel in none of 12 spellings
   (ISO, m/d/yy, Excel serial, UTF-16 …); under a typed date identical whatever the PRIOR's AND the CURRENT's status dates;
   the Timeline's export independent of the Compare pair and the reverse; Swap x2 == no swap. Positive control: the
   CURRENT's date is found. Teeth: on X5b `A==R False` x3 and the sentinel found in all three. PRINT (p14, real Chromium,
   a drawn reversed pair): the screen shows the alert and the PRIOR's date, the print media show neither.
   New messages: dates and fixed words only; `where` of the one new refusal is "the record's <slot> schedule"; stderr of
   every probe 0 bytes.
7. WITNESSES: T `62 passed in 205.80s`; pristine src + T's tests `58 failed, 4 passed` (the 4 = negatives of unchanged
   behaviour); the 4 moved pin files T 151 passed / pristine `14 failed, 126 passed, 11 skipped`. No assert deleted (C7).
8. GATE: ruff check . clean; ruff format --check . 2504 files; mypy 2.3.1 AND 2.5.0 `Success: no issues found in 195 source
   files`; bandit rc 0; node --check rc 0. 21 test files naming DD's words / record / routes, one per run, on a full copy:
   1,344 passed, 0 failed; test_lodestar_studio_browser.py 80 passed; archive rebuilt in a copy: test_lodestar_pyz.py
   36 passed, test_lodestar_py310.py 11 passed.

## MY MUTANTS vs the witness module (62 tests, whole)
SURVIVE: X1, X2, X4a, X4b, X14, X15, Z2a (each `62 passed`).  RED BY NAME: X5 `11 failed` (PRIOR's date recorded), X5b
`3 failed` (recorded only for a reversed pair), X3 `1 failed`, X17 `1 failed`, X26 `2 failed`.

## FINDINGS
- T-1 TEETH (NUMBERS seam; REFUTES R-189's "the xlsx draws no data date — byte-identical under V4, pinned as an
  equivalence"). The Excel export is built from the DECK laid out at the data date; its Notes sheet states the slide count,
  and the count moves with the date. Printed: Timeline Hard_File K=1 at 2026-07-07, K=2 at 2026-12-12 -> Notes 'none' vs
  "This schedule needs 2 slides…"; Compare, the four Hard_File goldens: K moves with the date on 6 of 12 ordered pairs.
  Reproducer (p9.py, clock 2026-12-12, PRIOR Hard_File_updated, CURRENT Hard_File_updated2):
  `T : state 2026-09-10 | pptx 3 slides | Notes "This comparison needs 3 slides…"`
  `X1: state 2026-09-10 | pptx 3 slides | Notes "This comparison needs 2 slides…"` (the workbook contradicts its own deck).
  X1 (`compare_workbook(st, self._dates("timeline")[0], …)`) `62 passed`; X2 (`onepager_workbook(st, made, made, NAME)`)
  `62 passed`; both `197 passed` on test_lodestar_server.py and green on the five other files that call an xlsx route.
  T IS RIGHT (p9b: 10 of 10 cells, typed / cleared / swapped, the workbook equals its PowerPoint's slide count).
  FIX (tests only): a witness on a pair whose K moves, red by name on X1 / X2.
- T-2 TEETH (NUMBERS): no witness for a StatusDate whose time is not 17:00. X4a (`- 1 minute`: a 00:00 stamp read as the
  day before) `62 passed`; X4b (`- 8 hours`: a 07:00 stamp — TP2_Bridge_4x10_Calendar's, 2 tracked files) `62 passed`, and
  `550 passed` on the pin files + test_schedule_read.py. T is right (p2: TP2 07:00 and NEGFLOAT 08:00 draw their own day;
  p3: 00:00:00 / 23:59:59). FIX (tests only): TP2_Bridge + a 00:00:00 and a 23:59:59 case.
- T-4 TEETH (NUMBERS seam): the JSON ANSWER of POST /api/<action> (what the studio repaints from) is not witnessed for
  the page's date. Z2a (`self._dates(page if outcome is None else "timeline")`) `62 passed`, and `690 passed` on
  studio_api + schedule_actions + schedule_page + studio_browser. T is right (p16 18 of 18; Z2a: `FAIL swap answer | got
  ('compare', '2026-03-31', False, '2025-02-07', '2026-03-31') | want ('compare', '2025-02-07', …)`).
- T-3 TEETH (words gate): the per-page `dataDateStatus` key and the clear button's label are witnessed only where the
  Timeline and Compare agree. X14 `62 passed`, X15 `62 passed`; p15: T BAD 0, X15 BAD 2 (`Compare button ["File's status
  date"]` over an Excel CURRENT), X14 BAD 2.
- TEXT-1: tests/lodestar/test_lodestar_status_date.py, test_the_compare_excel_export_names_the_current_status_date_only_in_
  its_record's docstring: "The Excel export DRAWS no data date … V4 … changes NO byte of it" — false in general (T-1).
- NOTE N-1: a deck's slide count is a function of the data date, so Swap or a typed date can change it (p9b: Compare 3 -> 2
  slides after Swap; Timeline Hard_File 1 -> 2 at a typed 2026-12-12). Known for the Timeline (F4); measured here for Compare.
- NOTE N-2: restoring a nothing-typed export clears a typed date on both pages (pre-existing rule, said in the toast).
- NOTE N-3: a status date outside the plotted window is not drawn and the page says so; the legend still names it (m/d/yy).
- NOTE N-4: a 9999 status date draws without a 500 when the data is far from it; the near-edge 500 is R3 + R4's bound.
- NOTE N-5 (my instrument): a mutant copy needs tools/ and .githooks or test_lodestar_server.py / test_lodestar_pyz.py go
  red for the copy's sake (34 / 7 / 2 such reds re-run green).

## UNVERIFIED
- DESIGN-DD-v3.md is not on this machine: verified against R-178 / R-180 / R-189, not the design text.
- For a .mpp the oracle is the vendored converter's MSPDI (run by my own subprocess): no second .mpp reader exists here.
- The print sheet after lane P joins (p14 is T alone); the near-edge year-9999 bound (R3 + R4); Windows; the operator's files.
- The full suite (CI's); DD-FIX1's own mutants were not re-run by me; only one browser file was run.
