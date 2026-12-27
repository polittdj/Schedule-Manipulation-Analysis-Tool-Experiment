# R34-V1 RETURN — FIRST verifier (Fable) of lane R's R3 + R4 on T = $B/wt/R34 (0b4dac7 + the builder's diff)

Session 20 (lead A186), 2026-12-18. Nothing tracked was edited; nothing committed or pushed; T's archive not rebuilt.
Notes as I went: `$B/notes/R34-V1.md` (the plan was on disk BEFORE I read R34-B-RETURN.md). My instruments:
`$B/scratch/R34-V1/probe/` (doors.py, judge.py, extra.py, r3.py, browser_notice.py, law2.py, law2_one.py, carriers.py,
perf.py, mutants.py, surv.py, surv2.py). Logs: `$B/runs/R34-V1/`. Every Python run printed its IMPORT line (T's src or
the pristine copy's). $B = /tmp/claude-0/s/633146967856/scratchpad/build.

VERDICT: **0 PRODUCT.** R3 + R4 do what R-177 / R-178 / R-180 rule, at every door, on 3.13 and 3.10, and move no
committed deck. **TEETH: 7 mutants of the lane's own bounds survive the committed tests while the SAME mutants answer
HTTP 500 at the real door** (T1 below; 6 more survivors change no status code) — on a NUMBERS / LAW 2 stage those reopen the stage for a tests-only fix (ADR-0564).
2 TEXT. No lead ruling is needed before the fix loop; N1 (a measured cost of the ruled Q3) is for the lead and the ADR.

## 0. Equality (step 0 of the brief)
`git archive HEAD` + `git apply patches/R34-on-0b4dac7.patch` (14 files, clean) in a fresh copy (HP); `cmp` of T's 3,825
files (tracked + the 2 untracked test modules) against HP: **0 differ** (one "differ" line was a shell-quoting artifact of
a non-ASCII file name; `cmp` on the real name: same). So T == 0b4dac7 + R34-on-0b4dac7.patch. The page_model line sits
AFTER DD's W6 block, at the function's indent, before `model.banner, …` (DDB-X2 met).

## 1. The diff, read whole (campaign 1)
Every hunk is inside a function DESIGN-R-v2 §9 or R-180 names: intake.py `read` (+ two docstrings); server.py `_preview`
(+ its import); onepager.py `FIRST_DRAWN` / `LAST_DRAWN` / `OUTSIDE_DRAWN` / `can_draw` / the list row in `_read_sheet`;
onepager_risks.py `read_risk_sheet`; onepager_actions.py `parse_window`, `set_today`; session_payload.py
`DATA_DATE_UNDRAWN`, `schedule_from_record` (R-180 F2, after `_iso`), `_positional`, `restore_payload`, `_window`;
onepager_compare.py `CompareDoc.prior_extra_fields`, `compare_onepager_docs`, `extras_headers`, `compare_tableset`;
schedule_read.py `_shown_day`, `duration_day`, `_show_duration`; lodestar_schedule.py `document`'s extras line, `_headed`,
`_DAY_SUFFIX`, `_file_labels`, `differently_headed`; lodestar_studio.py `HEADED_DIFFERENTLY`, `_headed_notices`,
`page_model`, `_compare_rows`. Nothing else.

POLARIS-shared modules the diff touches (measured: `import schedule_forensics.web.app`, then `sys.modules`) — SIX of the
ten: reports/onepager.py, reports/onepager_risks.py, reports/onepager_compare.py, reports/schedule_read.py,
reports/session_payload.py, web/onepager_actions.py. What changes for POLARIS:
- onepager.py / onepager_risks.py: a list row / a risk row dated outside 0002-01-01 … 9998-12-31 is skipped with a
  problem line (R Q8, R-178 answer 5).
- **onepager_actions.py**: POLARIS's own routes call `set_today` (web/app.py :4359, :4454) and the window setter
  (`parse_window`) — a typed data date / a window outside the range is now refused on POLARIS too.
- **session_payload.py**: a record's data date outside is refused, its window not taken, on POLARIS's restore too
  (the schedule-record checks are never reached there: POLARIS hands no `schedule_sentences` and is refused earlier).
- onepager_compare.py: one dataclass field with a default and one defaulted parameter; POLARIS documents carry no
  `extra_fields` — no behaviour change. schedule_read.py: two new functions and a one-line refactor — none.
All four behaviour changes are N3's CLASS, which Q8 / R-178 answer 5 rule; Q8's text names only TWO modules (TEXT X2).
R-185's `xlsx_read` is untouched by this diff.

## 2. Witnesses red on HEAD's src, green on T (campaign 2)
Tests from T, src swapped (PYTHONPATH): HEAD's src — test_lodestar_drawn_dates "33 failed, 4 passed", compare_headings
red (the old heading / no notice lines read: the product's old behaviour, no harness error); T's src — "37 passed",
"10 passed", lane_s_dates "43 passed" (runs/R34-V1/witness_head.log, witness_t.log).

## 3. Doors (campaign 3) — own driver, HTTP only, one fresh session per case
doors.py: 23 hostile dates (0001-01-01, 0001-03-01, 0001-12-31, 0002-01-01, 1899-12-31, 1984-12-31, 1985-01-01,
2026-06-15, 9998-12-31, 9999-01-01, 9999-03-01, 9999-12-31, 10000-01-01, -0001-01-01, 0000-01-01, 20250207, 2025-02-30,
02/30/2025, and five timezone stamps incl. 9998-12-31T23:30:00-05:00 and 9999-01-01T00:30:00+05:00) x 72 doors: a
schedule's task Finish and StatusDate (Timeline, PRIOR, CURRENT uploads; then mapped, PRIOR swapped in); the typed data
date (form + /api/today, both pages); /api/preview's today and both window ends; the window control (form, both ends;
JSON); list cells (start, finish, the only row, Compare CURRENT); a risk's date; a record's today / window start /
window end / schedule row / status_date / list row / risk row in pptx, pdf and xlsx x both pages; the Title-only
PowerPoint; plus status_date as a number / list / null / "" / duplicated key / put in the PRIOR slot (then Swap), and a
Compare record whose one slot is undrawable over a session that holds a list and a pair. Data placed BESIDE each date
so the axis widens (F2b). Each case: entry reply, both pages' one-shot sentence, both pages' state JSON digest before
and after ("untouched"), the eleven routes, stderr. Judged by judge.py from hand-written rules (the range and the
sentences typed from the rulings).

| run | cases | HTTP 500 (cases / routes) | result |
| --- | --- | --- | --- |
| in-process, HEAD src (red first) | 1,656 | **159 / 745** | the class is live on 0b4dac7 |
| in-process, T src | 1,656 | **0 / 0** | 495 refusals by sentence, 495 session-untouched; 191 carry the new bound in 8 fixed sentence forms; the hostile date in 0 of them; the planted task-name marker in 0; every in-range ISO date and every non-date form answers as on HEAD (1,075 cases) |
| archive as a PROGRAM, T, Python 3.13.18 | 662 (9 dates) | 0 / 0 | 0 findings; stderr 0 bytes |
| archive as a PROGRAM, T, Python 3.10.20 (`-I`) | 662 | 0 / 0 | == 3.13 on 662 of 662 (entry, sentence, untouched, routes); == in-process T |

Archive: rebuilt in the copy HP ("wrote lodestar/LODESTAR.pyz (1,998,458 bytes, 60 members)", `--check` current) — the
builder's size. The typed / preview / window / second-slot cases were re-run with a real Quit (stderr read after exit).
- The eight fixed sentences seen (counts on T): record data date 36; intake 30; record status date list 25 / current 25
  / prior 1; window 24; record row list 18 / current 13 / prior 7; data date 12. The JSON doors answer the same words
  in their `banner` with status "warn" (20 of 20 checked apart).
- Stamp forms: the schedule door reads a stamp's own calendar date (…T23:30:00-05:00 on 9998-12-31 read; …+05:00 on
  9999-01-01 refused), no UTC shift, 3.10 == 3.13; every other door refuses a stamp by its pre-lane words, as HEAD.
- extra.py: malformed JSON (14 bodies each at /api/preview, /api/today, /api/window: numbers, lists, objects, null, a
  list page): T 0 HTTP 500 (HEAD: one — a list `page` with today 9999-03-01). The whole span 0002-01-01 … 9998-12-31
  as two rows, one row, or a window: 200 on every route, at most 2.6 s. Record slot keys are checked against the fixed
  three before any new sentence is built (a hostile key gets the pre-lane "…slot '…' is not one", R-189 N-1's sentence).
- Range soundness by reading + measurement: every date arithmetic of the layout stays inside the calendar for
  0002-01-01 … 9998-12-31 (`lo - 183 d`, `hi + 183 d`, `window end + 1 d`, the year band's Jan 1 of year + 1, next month).

## 4. LAW 2 (campaign 4)
- law2.py — every tracked schedule the program reads (72: 29 .mpp through the bridge + 43 MSPDI), every task drawn,
  clock pinned 2026-12-12, DD's default data date: Timeline pptx / pdf / xlsx and Compare (the file against itself) pptx /
  xlsx, digested by member: **360 of 360 exports identical HEAD vs T** (28,173 tasks, 28,100 drawn items; 72 distinct
  digests, so the instrument tells files apart; it DOES see a change: the extras column differs on 72 of 72).
- carriers.py — the 117 tracked .xlsx / .xlsm / .pptx / .pdf through the real doors (list, risks, Compare CURRENT,
  restore x 2 pages): 525 door results, **0 differ HEAD vs T**, 0 HTTP 500 (3 files over 12 MB not driven: named limit).
- With a duration extra chosen the exports DO move, as R-180 Q3 rules — see N1 for what moves besides the words.
- r3.py (37 of 37 pass on T): a duration heading goes through pptx / pdf / xlsx and back ONCE (record extras equal,
  workbook headings equal, no doubled day); Compare "Stage" / "Phase" with an 8 h and a 10 h day: drawer == workbook ==
  `Prior Stage (Text2)`, `Current Phase (Text2)`, `Prior Duration (d = 8 h)`, `Current Duration (d = 10 h)`; the same
  under a window, swapped after Swap, after a restore of each carrier, and with a restored PRIOR beside a held CURRENT;
  the notice names Text2 only, never the day; 1,505 declared days (1 … 1,499 minutes and larger): every heading strips
  back to the file's label; a pre-lane record gives no false notice; every value shown in `d` stands under a heading
  that names a day.
- browser_notice.py (the archive, chromium 158): the notice is visible with scripting on AND off (371 x 176 px), a
  hostile alias `<img src=x onerror=alert(1)>` is text (0 injected elements, 0 dialogs, 0 page errors), the Timeline
  page carries no such notice, stderr ''.

## 5. Mutants (campaign 5) — mine, one textual edit each, in copies ($B/mut/R34-V1/M0, M1), the four committed
witness modules as the judge (they are the only test files that know the new behaviour: grep)
83 mutants: **65 RED by name, 18 survive** (runs/R34-V1/mutants_*.log, mutants2_*.log; 0 "NOT APPLIED").
RED, among them: every bound removed (intake task / status, list row, risk row, parse_window, set_today, _preview,
record today, record status_date, record rows, record window), FIRST / LAST each moved one day either way and to the
calendar's edge, `any` for `all`, `<` at each end, each window operand, every new sentence with one word changed, the
value echoed into the intake and the status-date sentences; R3: every seam (extras_headers, compare_onepager_docs —
also the WRONG side passed —, compare_tableset, _compare_rows, page_model, lane / include / extras, both branches of
_file_labels, duration_day, _shown_day three ways, _headed's form, the notice's words, title, item, the pair reversed).

The 18 survivors (F18 and F19 share a row, N1c and N2b share a row):
| # | mutant | at the real door (surv.py / surv2.py: T, then the mutant in a copy) | class |
| --- | --- | --- | --- |
| N8b | list row: finish checked, START not | rows 0001-03-01 … 0002-01-05: T skips; mutant **5 of 11 routes 500** | TEETH T1 |
| N15b | record row: start checked, FINISH not | row 9998-12-26 … 9999-03-01: T refuses; mutant restores, **5 x 500** | TEETH T1 |
| N15c | record row: finish checked, START not | row 0001-03-01 … 0002-01-26: T refuses; mutant restores, **5 x 500** | TEETH T1 |
| N15d | record rows checked for the `list` slot only | a Compare record's rows in 9999: T refuses; mutant **5 x 500** | TEETH T1 |
| N14c | record status_date not checked in the PRIOR slot | prior key 9999-03-01, then Swap: T refuses; mutant restores, **5 x 500** | TEETH T1 |
| N13b | record data date checked for a Timeline record only | a Compare record's today 9999-03-01: T refuses; mutant **5 x 500** | TEETH T1 |
| N12b | `_preview` checked on the Timeline only | Compare preview today 9999-03-01: T 200; mutant **entry 500** | TEETH T1 |
| N3b | intake: a task's finish checked, START not | start 9999-03-01 over finish 9998 / none: T refuses, mutant loads (a reversed / undated task is left out: 0 x 500) | TEETH T2 |
| S7b | the typed data date's refusal not marked an error | the sentence shows as a pass toast (status "pass", role=status) instead of "warn" | TEETH T3 |
| F6 | the headed notice on the Timeline page too | T: 0 on the Timeline (browser look); the mutant's page was not driven (by reading: `page_model` then adds it on both pages) | TEETH T4 |
| F10 | `_DAY_SUFFIX` takes off whole hours only | a pair with a 450- and a 480-minute day, exported and restored (surv3.py): T no notice; mutant shows `PRIOR “Duration (d = 7.5 h)” — CURRENT “Duration”` — A-4's false notice | TEETH T5 |
| F18, F19 | the notice's tone / its id | cosmetic | TEETH T6 |
| N10d | parse_window: its two ends only | EQUIVALENT — 82,944 pairs of 288 token spans at both edges: 0 verdicts differ (a token is a day or one month; the bounds are a Jan 1 and a Dec 31) | equivalent |
| N1c, N2b | intake: a date BEFORE the first day not checked | EQUIVALENT — the reader drops every year before 1985 (`_parse_datetime`): the 0001 cases read alike on HEAD and T | equivalent |
| F10b | `_DAY_SUFFIX` not anchored | unreachable on real input: `_headed` writes the day at the END only; it differs only for an alias that itself contains " (d = N h)" | dismissed |
| F6b | (`prior is current` guard) | unreachable: two uploads are two documents | dismissed |

## 6. Time and memory (campaign 6) — the largest tracked MSPDI, Large_Test_File2 (2,125 tasks), two rounds each tree
intake.read best of 5: HEAD 1,174.9 / 1,173.1 ms, T 1,191.9 / 1,146.4 ms; tracemalloc peak 187.6 MB on both.
document with six duration extras: HEAD 93.9 ms, T 96.8 / 96.9 ms. Compare page_model: HEAD 158.6, T 159.8 / 144.9 ms.
compare_workbook: HEAD 263.9, T 270.0 / 241.7 ms. The new checks ALONE: intake's date scan 1,146 / 1,085 us;
`differently_headed` 9 / 8 us; tracemalloc peak of both 1.6 kB. No measurable cost (differences are inside the noise).

## 7. DD still holds on T (campaign 7)
The committed census (session20/dd-instr/census_dd.py.txt, unchanged) on T: `diff` against the committed
census_dd-T.txt over its 75 lines (POPULATION + 72 files + TOTAL + DIGEST): **empty**; TOTAL 72 / 72 / 67 / 67 / 0 /
10375 / 274, K_moves the two Hard_File files; DIGEST 3b43c04825fb61176b97fc70f812f23c0547601d2be023b2f7d5f1785352f2ef.
DD's witness module tests/lodestar/test_lodestar_status_date.py on T: "73 passed".

## 8. Gate statics and anti-weakening (campaign 8)
ruff check "All checks passed!"; ruff format --check "2595 files already formatted"; mypy 2.3.1 AND 2.5.0 "Success: no
issues found in 195 source files"; bandit exit 0; node --check exit 0.
Anti-weakening: the two changed test files — lane_s_dates asserts 23 -> 25, tests 8 -> 9; test_lodestar_schedule
asserts 119 -> 119; the 7 removed lines each carry a "was" / "RE-PINNED BY NAME" comment (R-180 Q16 / Q3): the builder's
two LEAD NOTES are complete; no other assert moved.
My battery on T (one pytest per file): status_date 73, restore_api 30, intake 38, studio_api 27, schedule_card 24,
lane_s_restore 13, deck_studio 13, session_payload 18 / 68 / 62 / 94 / 41, onepager_risks 90, onepager_compare 39 / 25 /
44, deck_exports 30, date_runs 92 (1 skipped: LODESTAR_PRISTINE_SRC unset), schedule_read 420, window_page 11,
standing_rules 7 — all passed; in the copy with the rebuilt archive: test_lodestar_pyz 36, test_lodestar_py310 23.
POLARIS One-Pager sample (13 tests/web/test_onepager_*.py non-browser files + reports/test_onepager.py +
test_onepager_window.py): see the last line of §11.

## 9. Findings

**PRODUCT: none.**

**TEETH**
- **T1 (seven survivors; each mutant answers HTTP 500 at the real door).** The committed witnesses prove each bound
  exists, never each OPERAND, SLOT or PAGE of it: a list row whose START alone is undrawable (N8b); a record row with
  ONE undrawable end (N15b, N15c — the witness moves both ends into 9999); a Compare record's rows (N15d — the witness
  restores a Timeline record only: R12's T-A again); a status date in the PRIOR slot (N14c); a Compare record's data
  date (N13b); the Compare page's preview (N12b). T itself is right at all seven (printed in §5). Fix: tests only —
  one case per operand / slot / page; my probes surv.py and surv2.py are the red-first evidence (each line "500s 5" /
  "entry 500" on the mutant, refused on T).
- **T2 (N3b).** No witness has a task whose START alone is undrawable; the intake's start check then changes only
  refuse-vs-load (no 500 either way). One case.
- **T3 (S7b).** Nothing pins that the typed data date's refusal is an ERROR (the "warn" toast); a pass toast survives.
- **T4 (F6).** Nothing pins that the Timeline page carries no "Fields headed differently" notice.
- **T5 (F10).** No witness restores a pair whose day is not whole hours (450 minutes: "d = 7.5 h"); a suffix pattern
  that takes off whole hours only survives, and brings A-4's false notice back after a restore (measured on the mutant).
- **T6 (F18, F19).** The notice's tone and id are unpinned (cosmetic).

**TEXT**
- **X1 (src comment, reports/onepager.py, above FIRST_DRAWN; POLARIS-shared).** "The layout widens its span by about
  six months either side and to whole months (:func:`plot_window`), so a date of the calendar's first or last year has
  no plotted span" is not what the code does. Measured on 0b4dac7: rows 0001-07-03 … 05 plot 0001-07-01 … 0001-08-01
  and draw (0 of 11); rows 0001-12-27 … 31 draw; rows 0001-07-02 … 05 answer 500 on 5 routes; rows 9998-12-27 … 31
  plot to 9999-01-01 and draw. The span is whole months round the data (and the data date within 183 days); what
  fails is plot_window's reach test `lo - 183 days` below 0001-07-03 (`hi + 183 days` past 9999-07-01) and the year
  band's "Jan 1 of the next year" for any plotted day of 9999. The BOUND is the ruled one (Q9); the sentence that
  explains it would mislead the ADR.
- **X2 (ruling text, for the ADR).** R Q8 / R-178 answer 5 name reports/onepager.py and onepager_risks.py as the
  POLARIS-shared modules. The diff changes POLARIS behaviour through FOUR: also web/onepager_actions.py (POLARIS's
  data-date and window controls now refuse) and reports/session_payload.py (a record's data date refused, its window
  not taken). Inside the ruled class; the ADR must name all four.

**NOTES**
- **N1 (NUMBERS, the measured cost of the ruled Q3 — for the lead and the ADR).** The day rides the extra's LABEL, so
  the slide's extras run grows (" · Duration (d = 8 h) 9.5 d") and the slide is laid out again. With Duration / Total
  Slack / Work chosen over the population (law2_one.py, 58 distinct file names of the 72): **K (slides) moves on 3 —
  24Hour Calendar.mpp 2 -> 3, Hard_File_updated3.mpp 2 -> 3, Hard_File_updated3.mspdi.xml.gz 2 -> 3** (sum K 371 ->
  374); placed items equal (21,152); placement differs on 53 of 58; a workbook column's width 10 -> 20; the record is
  equal once the day is taken off. R-180's line for Q3 was "deck_exports 30 (no F3 case carries a duration extra)": the
  slide-count move was not in front of the ruling. Decks with NO duration extra: byte-identical (§4). Q3's [no] (table
  headings only) is the alternative the design named. I did not treat this as a behaviour beyond the ruling.
- **N2 (ruled over-refusals, measured).** A task whose START alone is in 9999 loaded and drew on HEAD (0 of 11) and is
  refused on T; year-1 dates from 0001-07-03 drew on HEAD and are skipped / refused on T; a record window 0001-12-31 …
  0002-01-28 was taken and drew on HEAD and is silently not taken on T (R-96's "say so" is backlog). All inside Q9 /
  Q10 / Q10b as written (the builder's N3, re-measured).
- **N3.** `web/lodestar_actions.today_or` (an unbounded `date.fromisoformat`) has no caller in src or tests (dead code,
  pre-lane). Not a door.
- **N4 (my instruments' own errors, corrected before any verdict).** (a) the first "untouched" digest was taken while
  the setup's one-shot sentence still rode the state's HTML regions: 370 typed / preview / window cases read "touched"
  on BOTH trees; a second snapshot before the action fixed it and those cases were re-run on all four runs. (b) my
  first record edit left 8,000-year spans for mid dates (slow, same on both trees): every marker is now moved with the
  data. (c) the judge first read the JSON doors' words off a truncated body: judged apart (20 of 20). (d) my Excel
  serial cases never became dates (`_SERIAL_RANGE` is 20,000 … 80,000: years 1954 … 2119) — inert on both trees.
- **N5.** The builder's RETURN is accurate where I re-measured it (HEAD + patch == T; witnesses red -> green; statics;
  the 3.10 == 3.13 claim; its N3). Its census (818 lines, 0 differ) is a verdict census; mine adds the export
  differential. Its 41 red mutants did not include operand / slot / page splits — that is T1.

## 10. UNVERIFIED (what would settle each)
- The browser batteries and the full suite on T: not run (one browser look at the new notice only). CI is the judge.
- Windows / macOS; Python 3.11 / 3.12 (the archive was driven on 3.13.18 and 3.10.20 only).
- POLARIS's own pages were not driven (POLARIS is paused): its changes are judged through the shared functions at
  LODESTAR's doors and the POLARIS One-Pager test sample.
- A date-STYLED numeric Excel cell at the calendar's edges (what `xlsx_read` makes of serial 2,958,465): my serial
  cases did not reach it (N4 d). A workbook written by Excel itself with 12/31/9999 would settle it.
- N1's population is keyed by file NAME (58 distinct of 72 paths); the three extras are Duration / Total Slack / Work
  where the file offers them; other duration fields were not chosen.
- The three tracked files over 12 MB were not driven through the upload doors by carriers.py.
- The operator's own files (not in this container).

## 11. Late numbers
- POLARIS One-Pager sample on T (13 tests/web/test_onepager_*.py non-browser files + tests/reports/test_onepager.py +
  test_onepager_window.py, one pytest): "444 passed in 213.44s".
- Mutant totals re-counted from the four logs: 65 RED, 18 SURVIVED, 0 NOT APPLIED.
- T at the end of my run: `git diff HEAD` byte-identical to my first read of it; `git status --short` 14 lines (12 M +
  2 ??); lodestar/LODESTAR.pyz 1,988,875 bytes (0b4dac7's, NOT rebuilt: REBUILD NEEDED stands); /home/user/b738 untouched.
  My mutant copies M0 / M1 were restored after each edit (`cmp` against T: same).
