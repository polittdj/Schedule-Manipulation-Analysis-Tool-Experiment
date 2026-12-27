# R34-V2 RETURN — SECOND verifier (Fable 5.2) of lane R's R3 + R4 on the final T

Session 20 (lead A186), 2026-12-18. $B = /tmp/claude-0/s/633146967856/scratchpad/build. Nothing tracked was edited, nothing
committed or pushed, T's archive not rebuilt, /home/user/b738 untouched. My plan was on disk ($B/notes/R34-V2.md §1)
BEFORE any R34 note was read; R34-V1-RETURN.md was read afterwards (to reproduce its N1 condition and to avoid its
mutants). Instruments (mine): $B/runs/R34-V2/instr/ (v2lib.py + p01 … p13, mutants.py, mut_wide2.py, surv_*.py);
outputs: $B/runs/R34-V2/out/, law2/, statics/, mut/. Every in-process run printed its MODULE line (T's src or the
pristine copy's). Trees: T = $B/wt/R34; P0 = `git archive 0b4dac7` ($B/mut/R34-V2/P0); TC = a copy of T with the
archive rebuilt; MUT / MUT2 = mutant copies (each restored and `cmp`-checked against T after every edit).

## VERDICT

**1 PRODUCT created by R3 (P1), 1 PRODUCT pre-existing at the low end of the ruled range (P2), 6 TEETH, 1 TEXT.**
R4's bound itself holds at every door I could find (0 HTTP 500 on T over 2,734 sessions and restores; pristine red
first: 525 + 3,458 HTTP 500 on the two matrices that carry undrawable dates), the
restore doors touch nothing on a refusal, nothing is echoed, 3.13 == 3.10 through the rebuilt archive, and decks
without a duration extra are byte-identical to 0b4dac7 over my own population. R-195 already ruled P1, P2, X1 and the
teeth from a DRAFT of this file; §5 says what changed after that draft (X2 withdrawn to NOTE N6 on a pinned pre-lane
contract, the case count, T5) and that T has been edited by SRC-FIX since 07:35Z — the lead must re-rule X2.

## 0. Tree identity
`git archive 0b4dac7 | tar -x` + `patch -p1 < R34-final-on-0b4dac7.patch` (rc 0; sha256 6afc6162…5078e; 14 files), then
`diff -rq <copy> T -x .git -x caches`: EMPTY. T == 0b4dac7 + R34-final-on-0b4dac7.patch. `git status --short` 12 M + 2 ??.

## 1. FINDINGS

### PRODUCT

**P1 — R3 turns a file's oversized `<MinutesPerDay>` into HTTP 500 (regression created by E-11-F2's heading).**
`duration_day` (reports/schedule_read.py) computes `_trim(Decimal(_shown_day(schedule)) / 60)` OUTSIDE `display()`'s
`except ArithmeticError`; `_trim`'s `quantize(Decimal("0.01"))` raises `decimal.InvalidOperation` once the hours need
more than 28 digits. Reached through `_headed` in `web/lodestar_schedule.document`.
- Threshold, measured: `<MinutesPerDay>5999999999999999999999999999</MinutesPerDay>` — fine on both trees (heading
  "Duration (d = 99999999999999999999999999.98 h)"); `6000000000000000000000000000` (6e27) and anything larger up to
  4,300 digits — T answers **500 "LODESTAR hit an unexpected error."**; pristine 0b4dac7 answers 200 / 303 and shows "0 d".
- Doors on T (p09 / p09b, in-process; p11 / p11b, the rebuilt ARCHIVE as a program, 3.13.18 and 3.10.20 `-I` alike):
  `POST /onepager/mapping` and `/onepager-compare/mapping` (add Duration, Total Slack or Work), `POST /api/mapping`,
  and the UPLOAD doors `POST /onepager/upload` (script and no-script) and `/onepager-compare/upload` whenever the slot
  the file lands in already shows a duration extra or starts from the other slot's fields.
  Printed: T "TIMELINE replace: upload 500 | <500: LODESTAR hit an unexpected error.> | untouched=True";
  "add Duration via /api/mapping: 500"; P0 the same lines "upload 200 | [pass] Read h.xml: 3 tasks…" / "303".
  Archive: T-archive "MinutesPerDay of 28 digits … add Duration -> [500]" on 3.13 and 3.10; 0b4dac7's committed archive
  "[303]"; 4,301+ digits are refused by the pre-lane sentence on all three.
- Not a wedge and not a leak: the session is untouched (fingerprint equal), nothing is echoed, stderr 0 bytes; a
  non-duration field still adds (303). No real MS Project file carries such a day (its option stops at 1,440) — this is
  the hostile-file class the lane exists to close (R-110: "never a 500"), and the lane CREATED this one.
- Remedies seen, none built (a behaviour choice = the lead's): (a) `duration_day` answers `""` on `ArithmeticError`
  (the heading then names no day over values the pristine tree already shows as "0 d"); (b) the reader bounds
  `<MinutesPerDay>` (a new refusal); (c) the heading keeps a day written without the two-decimal quantize.
  Witness owed with the fix: the threshold pair above at the mapping door AND an upload door, red on T by name.

**P2 — PRE-EXISTING (identical on 0b4dac7), inside the ruled range's low end: the data-date SCRUBBER commits a date
1,900 years off on a slide of years 0002 … 0099.** `Date.UTC(y, m, d)` maps a year below 100 to 1900 + y:
`web/static/lodestar_studio.js:606` (`addDays`) and `lodestar_slide.js:486` (`days`). Measured in chromium 158 (p07)
with ONE ArrowLeft on the slider, T and P0 alike:
`year-0050 … box = '1950-02-27' | committed server today: 1950-02-27 | log: 'Data date 1950-02-27'` (the slide is of
0050-01 … 02: the red line vanishes); `year-0002 … 1902-02-27`; `0099/0100 … 2000-01-30`; control `year-0150 …
0150-02-27` and 2026 right. R4 did not create it, but R4's ruled sentence now SAYS "a slide draws dates from 0002-01-01",
and V1's "range soundness" covered the server's arithmetic only. A wrong committed data date is a NUMBERS defect; the
realistic way in is a mistyped year in an ISO cell or `1/0026`-style month token (`1/5/0026` reads as 2026, `1/0026`
as year 26 — pre-lane, measured in p06's oracle correction). Lead's choice: fix the two JS lines (`setUTCFullYear`),
raise FIRST_DRAWN to 0100-01-01 (moves the ruled Q9 sentence), or disclose.

### TEETH (each: survives T's four witness modules AND the wider battery named; T itself is right)

| # | my mutant (one textual edit) | T at the real door | the MUTANT at the real door | class |
| --- | --- | --- | --- | --- |
| T1 | m01 — the list row's bound applied to the START · FINISH layout only (`if new and not (can_draw…`) | forced `date-status` list, cell `12/30/9998 - 1/2/9999`: skipped by the sentence, 0 x 500 | row read, **6 routes 500** ("year 10000 is out of range") | the bound's LAYOUT operand is unwitnessed (also survives test_onepager.py + date_runs + window_page: 148 passed) |
| T2 | m10a / m10b / m10c — intake's scan skips SUMMARY tasks / MILESTONES / the file's FIRST task | each refused "…was not loaded: it holds a date no slide can draw…" | file loads; mapped: **6 routes 500** each | which TASK carries the date is unwitnessed |
| T3 | m12a — the record's FIRST data row (row 2) unchecked | pptx, pdf, xlsx: "Nothing restored … row 2 of the record's list schedule carries a date no slide can draw", untouched | restore **500**, session touched, **6 routes 500**, all three carriers | the witness edits task 4's row only |
| T4 | m30a / m30b / m30c — Total Slack / Work / a custom Duration1 lose their day; m26 — the day to ONE decimal | "Total Slack (d = 8.33 h)", "Work (d = 8.33 h)", "Effort (Duration1) (d = 8.33 h)" | "Total Slack", "Work", "Effort (Duration1)" over values in `d`; "d = 8.3 h" | E-11-F2 is witnessed for std:Duration and whole / half hours only (R-180 Q13's two decimals unpinned) |
| T5 | m32 — the headed notice compares the FIRST common extra only | PRIOR extras Duration, Work, Text2 "Stage": the notice names `PRIOR “Stage (Text2)” — CURRENT “Phase (Text2)”` | no notice (R-91's silent pairing back) | E-11-F1's notice is witnessed with the differing field FIRST among the common extras only |
| T6 | m10d — inactive tasks unchecked; m13 — `/api/preview` with `example: true` takes an undrawable date | refused / dataDate = the clock | loads (the task is left out: 0 x 500) / dataDate 9999-01-01, 0 x 500 | no status code moves (R34-V1's T2 kind) |

Equivalent (printed reason): m02a / m02b (a risk's date checked at ONE end only) — a risk token is a day or one whole
month and the bounds are a Jan 1 and a Dec 31: 9 tokens, identical answers on T and both mutants.
Mutant totals: 35 (one textual edit each; 0 NOT APPLIED): 20 RED by name in the four witness modules; 1 more RED in the
wider battery (m20, a "Prior …" heading blank where PRIOR lacks the field:
`test_lodestar_schedule_card.py::test_what_the_tables_do_with_an_extra_the_other_slot_lacks_is_said_on_each_card`);
2 equivalent; **12 survive both batteries** (the table: 5 of them answer HTTP 500 at the door — m01, m10a, m10b, m10c, m12a).
Wider batteries, each run unmutated first in the same copy: lists 148 passed 1 skipped; intake + schedule_actions 77
passed (+ 5 that need the tracked .mpp files the copy lacks); record 192 passed; studio_api 27 passed; headings 703
passed (+ 27 of test_schedule_read.py that need 00_REFERENCE_INTAKE). RED by name among the 20: record window start / end, set_today per page, record rows after the first, status-date key per
slot, every sentence with the value echoed into it (list row, risk row, window, typed date, record row, record data
date), FIRST_DRAWN moved to year 100, `can_draw` reading its first / last operand only, the CURRENT side headed by the
PRIOR's label, the workbook / the drawer headed without `prior_extra_fields`, the notice skipping the include flag or
needing held schedules, the day read from the calendar instead of the declared day.

### TEXT
- **X1 (created by R4; reports/onepager.py `_read_sheet`, POLARIS-shared).** A list row SKIPPED for an undrawable
  date keeps the note its span earned before the bound: `row 3 (A · probe): “12/9999” names a month, not a day — drawn
  across the whole month` stands beside `row 3 (A · probe): a date — a slide draws … only; skipped` (also the "range in C
  ends on D's finish — read as …" note). The note is false: nothing is drawn. `notes.append(row_note)` sits above the
  bound; the risk reader has them in the right order. (p12, T vs P0 printed.)

### NOTES
- **N1 — R34-V1's N1 CONFIRMED under its own condition, and NOT general.** Through the real door with my own
  injection (Text30 = "All", Flag20 on every dated task, clock 2026-12-12, extras Duration + Total Slack + Work; the 61
  tracked schedules whose Text30 / Flag20 are free): no extras 72 -> 72 slides (0 differ); with the three extras 97 ->
  101: slide count **2 -> 3 on 24Hour Calendar.mpp, Hard_File_updated3.mpp and Hard_File_updated3.mspdi.xml.gz** (two
  tracked paths) — V1's three names exactly. Under a DIFFERENT mapping (one swimlane per level-1 summary; all dated
  non-summary tasks, and every 4th) the count does not move at all: 122 uploads, 167 -> 167 slides for one, three and
  six duration extras; items per slide move on 3 / 5 / 19 of the 122.
  WHAT A USER SEES: every drawn bar's label carries the extras run, and each duration field's NAME in that run is now
  followed by the day — `… (5/13/26 – 5/15/26) · Duration 3 d · Work 3 d` becomes `… · Duration (d = 8 h) 3 d · Work
  (d = 8 h) 3 d`: +10 characters per duration extra on EVERY bar (the run's total length over my population: 306,428
  -> 356,858 characters with one extra; 405,009 -> 521,195 with three). Labels are packed into rows, so longer labels
  take more rows and the tail of a crowded slide moves to the next one (24Hour Calendar: paragraphs per slide
  [321, 172] -> [267, 211, 46]); no item is dropped (label counts equal). Tables gain the same words once, in the
  heading. A deck with no duration extra is byte-identical.
- **N2 — R34-V1's UNVERIFIED "a date-styled Excel cell at the calendar's edge" SETTLED.** `xlsx_read` hands the bare
  serial on; 2958465 (12/31/9999), 2958466 and 2958100 are outside `_SERIAL_RANGE` and read "unreadable start date …
  skipped" (pre-lane sentence, 0 x 500); a serial can only be a date of 1954 … 2119.
- **N3 — no other MSPDI date door.** 404 files with 9999 / 0001 / 1984 dates in 15 other task fields, Baseline,
  Date1 / Start1 / Finish1, five project dates, StartDate, calendar exceptions (a point and 1985 … hostile),
  assignments and time-phased blocks, six link lags — on 2026 data and on 9998-12 data; Timeline with six date extras,
  a Compare pair with a driving-slack target and both switches, Swap: 0 x 500 on T AND on 0b4dac7. Only Start, Finish
  and StatusDate become drawn dates; a shown date extra is text (`12/31/99` for year 9999 — two-digit years, pre-lane).
- **N4 — the low bound is unreachable through a schedule** (`_parse_datetime` reads every year before 1985 as absent,
  as V1 said) and through `m/d/yyyy` cells (`1/1/0001` is 2001): it is reached by ISO cells, month tokens, the window,
  the typed date and a record only.
- **N6 — a heading over an empty PRIOR column names CURRENT's day.** PRIOR on an 8-hour day, CURRENT on a 10-hour
  day, Work chosen by CURRENT only: the workbook and the drawer head the empty column `Prior Work (d = 10 h)` (measured,
  p13: `Prior Duration (d = 8 h)` 9.5 d, `Current Duration (d = 10 h)` 7.6 d for one stored 76 h — right — then `Prior
  Work (d = 10 h)` blank). The pre-lane contract G34 pins "Prior <CURRENT's label>" for such a column and each card
  says "the tables leave it blank for PRIOR", so no value is mis-headed; only the word "Prior" stands beside
  CURRENT's day.
- **N5 — my instruments' errors, corrected before any verdict.** (a) p06's oracle called `1/1/0001` year 1 (the reader
  says 2001): 208 false "WRONG"; oracle corrected, re-run: 650 judged, 0 wrong. (b) p08's first alert pattern matched
  another sentence; replaced by the notice key (p08b). (c) p05 was too slow to finish; p05b is the reduced matrix.
  (d) two mutant runs were killed mid-edit: the copy was re-`cmp`'d and restored each time before the next run.

## 2. MEASURED (T vs pristine 0b4dac7; "500" = HTTP 500 at any of the eleven GET routes, the two previews or the entry)

| probe | cases | T | 0b4dac7 |
| --- | --- | --- | --- |
| p02 other MSPDI date fields (N3) | 404 files x 3 states x 13 doors | 0 x 500 | 0 x 500 |
| p03 lists, data date, window INSIDE the range, both edges | 672 sessions | 0 x 500 | 0 x 500 |
| p06 list rows (START·FINISH, forced date-status, Compare) and risk rows generated FROM dates; oracle = plain `datetime` | 650 judged | 0 wrong, 0 x 500, 368 skips in ONE sentence form | 368 wrong (the row drawn), **3,458 x 500** |
| p05b REAL exports with a doctored record (the real writers, payload patched in my process): today, window, rows, status_date, risks, + R2's row-number bound; pptx / pdf / xlsx; restore and list-slot routes; empty and edge-holding sessions | 1,008 restores | **0 x 500, 0 echoed, 0 refused-but-touched** | 525 x 500, 80 took the date ("Data date 9999-12-31 … applied"), 75 touched then failed |
| p08 / p08b DD x R4 (status date at the bound, typed wins, reversed-roles alert, Swap, undo / redo, restore into an edge session) | 8 scenarios | 0 x 500 | crashes at the first typed 9999-01-01 |
| p11 the rebuilt ARCHIVE as a program | 83 lines | 3.13.18 == 3.10.20 (`diff` empty), stderr 0 bytes both, 500 only at P1's two lines | — |
| p10 / p10b the headed notice | 2 pairs x 3 exports + browser | on the page and in state only; in NO export; a hostile heading is text after a script repaint (0 elements, 0 dialogs) | no notice |

LAW 2 over the tracked population (p04b): 61 schedules x 2 mappings = 122 uploads, 5,039 drawn items — no extras
122 / 122 IDENTICAL (state JSON bytes, pptx by member, pdf bytes, xlsx by member); a WBS extra 122 / 122; Compare (a
file against itself) 122 / 122; with Duration chosen all 122 differ on both pages, as ruled.
DD: the drawn data date == ElementTree's `StatusDate` at 9998-12-31; the slide says "data date 9998-12-31".
Statics on T: ruff check "All checks passed!"; ruff format --check "2595 files already formatted"; mypy 2.3.1 and
2.5.0 (its venv, version printed) "Success: no issues found in 195 source files"; bandit rc 0; node --check rc 0.
In TC (a copy of T with the archive rebuilt: "wrote lodestar/LODESTAR.pyz (1,998,928 bytes, 60 members)", `--check`
current, members == T's src): test_lodestar_pyz + test_lodestar_py310 + the four witness modules, one pytest,
LODESTAR_PYTHON310 set: "196 passed in 57.99s". T's four witness modules alone (the mutant copy, src == T): "137 passed"; the wide R4 battery (session_payload x 5, onepager,
date_runs, risks, window, restore_api, intake, status_date, studio_api): 684 passed, 1 skipped, 5 failed — the five
are `test_lodestar_intake.py` tests that need the tracked .mpp files my copy does not hold (environment only).

## 3. UNVERIFIED (what would settle each)
- The full suite and the browser batteries on T (CI is the judge); Windows / macOS; Python 3.11 / 3.12.
- P1 on 3.11 / 3.12 (Decimal's default context is the same; the archive was driven on 3.13.18 and 3.10.20).
- P2 in Firefox / Safari (`Date.UTC`'s two-digit rule is ECMAScript's, so it should hold: not run).
- POLARIS's own pages (paused): its changes were judged through the shared functions at LODESTAR's doors.
- The 11 Large Test File schedules (they already use Text30 / Flag20) in N1's one-lane condition; my natural-mapping
  run of them (p04) was not completed. V1's law2.py covered them.
- The operator's own files (not in this container).

## 4. For the lead (what I would rule; none of it built)
1. **P1: fix now** (ADR-0564: a PRODUCT regression the lane created reopens the stage). Smallest remedy that moves no
   other decision: `duration_day` returns `""` when the day cannot be written (catch `ArithmeticError`), with a witness at
   the mapping door and at an upload door for `<MinutesPerDay>6000000000000000000000000000</MinutesPerDay>` (red on T by
   name, green on 0b4dac7's behaviour "303 / 0 d"). The alternative (refuse the file) is a new refusal.
2. **P2: rule fix / bound / disclose.** Two JS lines (`setUTCFullYear` after `Date.UTC`) close it; it is pre-existing
   and outside R3 + R4's diff, so it may be its own item — but the ADR should not say the range 0002-01-01 … 9998-12-31
   is sound for the PAGE until it is.
3. **T1 … T3: a tests-only loop now** (the R-193 T1 class: five mutants answer HTTP 500 at the real door while every
   committed test passes): one case each for a forced date-status list, a summary / a milestone / the file's first task
   carrying the date, and a record whose FIRST data row carries it. T4 … T6 ride it or go to stage E.
4. **X1:** move `notes.append(row_note)` below the bound (words only; POLARIS-shared).

## 5. READ THIS FIRST IF YOU READ AN EARLIER COPY OF THIS FILE (R-195 was ruled from the draft on disk at about 07:25Z)
- **The tree moved under this report.** Another agent (SRC-FIX, lead ruling R-195) began editing T at 07:35:11Z
  (file times: reports/schedule_read.py 07:35:32, tests/lodestar/test_lodestar_drawn_dates.py 07:35:50,
  reports/onepager.py 07:35:58, tests/lodestar/test_lodestar_compare_headings.py 07:36:11). EVERY measurement above was
  taken on T == 0b4dac7 + R34-final-on-0b4dac7.patch: my last run that imports T's src ended 07:24Z; the mutant and
  archive runs use copies; `git diff HEAD | sha256sum` on T read 41a0f7b3950debaf at 07:33Z and 43a00288c8e57fac at
  07:35Z. The tree I verified is preserved byte for byte in $B/mut/R34-V2/TC (src and tests; its archive rebuilt).
  I measured NOTHING on the edited tree: SRC-FIX's fix of P1 / X1 is unverified by me.
- **"0 HTTP 500 in 4,700+ cases" (the draft's words, quoted in R-195) is NOT a number I can print.** The measured
  number is **2,734 sessions and restores** (404 + 672 + 650 + 1,008; each drives 5 to 39 routes), 0 HTTP 500 on T
  outside P1. Please carry 2,734.
- **X2 of the draft is withdrawn as a TEXT finding: it is NOTE N6.** After the draft I found that the heading of a
  PRIOR column for a field PRIOR does not choose is a PINNED pre-lane contract (G34):
  `tests/lodestar/test_lodestar_schedule_card.py::test_what_the_tables_do_with_an_extra_the_other_slot_lacks_is_said_on_each_card`
  asserts `heads[-4:] == ["Prior Phase (Text2)", "Current Phase (Text2)", …]` and that each card says "the tables leave
  it blank for PRIOR"; my mutant m20 (that heading blanked) goes RED there BY NAME. R-195 ruled X2 "BUILD" from the
  draft: any build of it moves that assert (anti-weakening: a by-name re-pin and a lead note), and what R3 added is
  only the DAY in such a heading ("Prior Work (d = 10 h)" over an empty column). The lead should re-rule X2 knowing this.
- **T5 of the draft named m20 and m32; m20 is RED (above). T5 is m32 alone.** Totals: 35 mutants = 21 RED by name
  (20 in the four witness modules + m20 in schedule_card), 2 equivalent, 12 survivors, 5 of which answer HTTP 500.
