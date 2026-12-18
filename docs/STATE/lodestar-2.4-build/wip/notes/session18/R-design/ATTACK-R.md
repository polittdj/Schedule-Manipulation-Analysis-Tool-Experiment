# ATTACK-R — lane R, STEP 2 (attacker R-A, session 18, lead A184; Opus 5.5)

Every agent this session is Opus 5.5 (Fable is spent until 2026-12-17 05:00Z), so ADR-0564's Fable verifier is not met here.
T = `$B/wt/R` (detached ba09ff5). I only read it: `git status --short` is empty after every run. My prototype is a COPY at
`$B/scratch/R-A/proto`: T with `R-proto-v1.patch` applied (`patch -p1`, clean) and the archive rebuilt there (1,963,398
bytes, 59 members). The commands and the printed lines are in `$B/notes/R-A.md`. My probes are in `$B/scratch/R-A/probes/`
(they go with the container, but each one is described in the notes well enough to re-create). "Archive as a program" means
`python LODESTAR.pyz --no-browser --no-shortcut`, driven over HTTP by `tests/lodestar/lodestar_probe.request`. I read
DESIGN-R, R-D's notes and RETURN, and the patch WHOLE, and treated them as testimony.

## 1. Verdicts, premise by premise

| # | premise (DESIGN-R) | verdict | printed line (probe) |
| --- | --- | --- | --- |
| P1 | E-08-F2: the mechanism is `errors="replace"` and then a str handed to expat. RED on T | SURVIVED | T 3.13 AND 3.10: `cp1252 decl windows-1252 READ ['Caf� se�al'] fffd=2`, `latin1 bytes decl UTF-8 … fffd=2` (a12_enc.py, my own bytes, intake.take) |
| P2 | E-08: there is ONE door, `intake.read -> read_mspdi` | SURVIVED | grep: `read_mspdi`'s only caller in `src/` is `lodestar/intake.py:191` |
| P3 | E-08: strict decode plus expat's XmlDeclHandler, with fixed words, giving one answer on 3.10 and 3.13 | SURVIVED | proto, both interpreters: the two Latin-1 forms give `REFUSED The file's bytes are not UTF-8 text…`; `ascii decl US-ASCII` gives `REFUSED The file declares a text encoding other than UTF-8…`; UTF-8 in lower case, no declaration, a declaration without an encoding, and `encoding = "UTF-8" ` with spaces all `READ ['Café señal'] fffd=0` |
| P4 | "the census of every committed schedule is unchanged" (E-08 + N3's intake check) | SURVIVED | THROUGH THE DOOR (a6_census.py: `intake.take`, with the .mpp files converted live by the bridge): T 71 READ, proto 71 READ, `diff` empty ("census IDENTICAL") |
| P5 | E-11-F1: `extras_headers` has two call sites, and `CompareDoc.extra_fields` is CURRENT's alone | SURVIVED | grep: `onepager_compare.py:2956` and `lodestar_studio.py:1399` only; the slide draws CURRENT's values only (`extras_text(r.current_extras, …)`) |
| P6 | E-11-F1: the notice's words are true ("headed differently in the two files") | **FELL** (TEXT) | a4_e11.py, BOTH files "Phase", day 480 vs 600, Duration mapped: `NOTICE … 'PRIOR “Duration (d = 8 h)” — CURRENT “Duration (d = 10 h)”'`. The files head Duration ALIKE. The pair differs only by LODESTAR's own day suffix (E-11-F2 writes it into the label, and `differently_headed` reads `extra_fields`) |
| P7 | E-11-F2: the day named is the day used | SURVIVED, with NOTES | a8_day.py: 480 `d = 8 h` 9.5 d; 450 `d = 7.5 h`; **500 `d = 8.33 h`** (499.8 min: the day is ROUNDED); a task in elapsed format under `d = 8 h` shows `3.17 ed` |
| P8 | E-11-F2 via the label: a restore keeps the day | PARTLY | true for records this lane writes. A record written BEFORE this lane carries no day, and its restored side heads "Duration" with no day named. A restored doc keeps a mapping, so the F1 notice compares it and would say "PRIOR “Duration” — CURRENT “Duration (d = 10 h)”" (by reading; not run) |
| P9 | E-20-F1: the new witness and its M2 twin | SURVIVED | proto: `pytest test_lodestar_py310.py -k schedule` gives `2 passed, 11 deselected in 13.33s`. NOTE: the oracle compares zip BYTES made by two interpreters' zlib builds (here 1.3 vs 1.3.2, equal). On CI's macOS / Windows runners this is UNVERIFIED; comparing the decompressed members would remove the dependence on zlib |
| P10 | D1/D2: a depth bound checked first gives one answer at all FOUR sites | SURVIVED for depth | PDF door W14 (R-D had not run it), a9_pdf.py: **T python3.10: deep 1100 → 500, deep 3000 → 500** (RED, D2's class at the PDF door); T 3.13: "carries no LODESTAR slide"; proto 3.13 AND 3.10: 303 on both, no 500 |
| P11 | D1/D2: "a flat scan, no recursion … a 19 MB record scans in 0.57 s" | **FELL** (PRODUCT, introduced by the fix) | a1_regex.py: on an UNTERMINATED string of escaped quotes the scan is QUADRATIC: 32,001 chars take 3.438 s (3.10: 3.090 s), while json.loads refuses the same input in 0.0001 s. Through the doors (a2_hang.py / a9_pdf.py): **T** answers at once (`restore 303 'the record is not JSON' in 0.0s`; `/api/title 400 in 0.0s`; PDF 303). **proto** gives `restore NO ANSWER in 40.0s`, `GET /api/state NO ANSWER`, `/api/title (60 KB) NO ANSWER in 60.1s`, `PDF NO ANSWER in 30.0s`, `quit: TimeoutError` — the H1 class (the one lock held) through all four sites, on 3.10 and 3.13 |
| P12 | H1: bounding the row NUMBER closes the class | **FELL** (same class left open; pre-existing on T) | a7_width.py: a 60 KB record (row 2 given 20,000 cells, last row 100,000, both INSIDE the new bound) gives `restore 303`, then the xlsx export `NO ANSWER (RemoteDisconnected) in 34.9s`, and the kernel killed the process for lack of memory. Scaling: W1000×N1000 takes 1.2 s / 2.53 MB; W1000×N4000 takes 4.7 s (T) and 5.2 s (proto), 10.07 MB. `_rows_table` pads every row to the widest row. The workbook door bounds this (`_MAX_COLUMNS` 16,384, `_MAX_PADDED_CELLS` 20,000,000); the JSON doors bound neither |
| P13 | N3: the class is closed where a date ENTERS (list, risk, window, record, schedule) | SURVIVED for those doors | R-D's lines; mine: the low edge holds (`0002-01-01..0002-03-01` list with data date `0001-07-05` gives `[200 x5]`) |
| P14 | Q10: "the data date needs no bound" (measured false as a door) | **FELL** (PRODUCT, on proto) | a3_today.py: list `9998-10-01..9998-12-31` gives `[200 x5]`; data date **9999-06-30** (or 9999-07-01) typed in the page's control gives **[500, 500, 500, 500, 500]**. a5_rec_today.py: the record's `"today":"9999-06-30"` gives restore 303, then **[500 x5]** (3.13 AND 3.10). a13_preview.py: `POST /api/preview {"today":"9999-06-30"}` gives **500**. Mechanism (a3b_trace.py): `ValueError year 10000` at `timescale` (`ye = min(dt.date(yb.year + 1, 1, 1), t1)`, the year band). `plot_window` sets `hi = today` when today ≤ hi + 183 days, so any t1 inside year 9999 fails. R-D's r3c measured only a data date MORE than 183 days past the data |
| P15 | the list of moved pins is complete (8 pins in 3 files) | **FELL** | `tests/lodestar/test_lodestar_lane_s_dates.py` (not among R-D's runs): proto gives `2 failed, 37 passed` (`::test_this_interpreter_answers_every_case_as_written_by_hand`, `::test_python_3_10_gives_the_same_answer_as_this_interpreter`); T gives `39 passed`. Its probe restores every case with the window `[text, "9999-12-31"]`, so on proto EVERY window answer is `None`. ANTI-WEAKENING: setting the expected answers to None would erase the test's window half. The window's END (and the `0001-01-01` start) must move to drawable dates |
| P16 | the carriers move no committed file | SURVIVED (vacuous for records) | a10_carriers.py: all 117 tracked .xlsx/.pptx/.pdf through `read_list` and `restore_export`: `diff` empty; 91 lists read alike. **0 committed files carry a LODESTAR record**, so only the hand-built probes hold the record doors |
| P17 | the XML depth of the schedule reader is not a D1-class site | SURVIVED | a11: `<X>`×n inside `<Project>`, n = 1,000 / 20,000 / 200,000: `READ 16` on T and proto, on 3.13 and 3.10 |
| P18 | R-D's other files green | SURVIVED (sampled) | proto: test_pptx_roundtrip 73 passed; test_schedule_slack 127 passed; the LibreOffice schedule-Compare round trip 1 passed |

## 2. Findings for the fold (R-F) — each with its measured remedy space; the choice is the designer's

- **A-1 (PRODUCT, created by the prototype; P11).** The `json_too_deep` regex restarts at every quote of an unterminated
  string. The remedy I measured (probe a1b_fixed.py; it is not a decision) makes the closing quote optional:
  `"[^"\\]*(?:\\.[^"\\]*)*"?|[\[\]{}]`. That runs in linear time (4,000,000 chars in 0.394 s) and gives the same verdicts as
  the old regex on 3,000 random well-formed JSON documents (0 differ). Witness: a 200 KB record, an API body and a PDF
  attachment of escaped quotes, each answered within a bound, red on the prototype. Mutant: the old regex.
- **A-2 (PRODUCT on proto; P14 → Q10 should be [yes], or the bound must change).** A data date up to 6 months past
  LAST_DRAWN reaches the year-10000 band through three doors: the control, the record and the preview (DD's StatusDate
  default would be a fourth, not run). There are three ways out: (a) bound the data date like the other dates (the same
  constant, refused by name at the control, the preview and the record); (b) LAST_DRAWN ≤ 9998-07-01; (c) the year band
  never builds year + 1 past 9998. Witnesses W-A2a/b/c are the three doors, each red on proto as printed.
- **A-3 (same class as H1, pre-existing; P12).** The record's row WIDTH × last row builds the restore sheet. The JSON doors
  should take the workbook door's own bounds, from one source (`_MAX_COLUMNS` per row, `_MAX_PADDED_CELLS` for
  last × widest), refused by name. This needs a QUESTION to the lead: it widens H1's ruled item to its second dimension.
  The witness: a small record, measured by time and bytes, never at the size that drew the kernel's OOM kill.
- **A-4 (TEXT; P6).** `differently_headed` must compare the FILES' labels (without LODESTAR's day suffix), or the words
  must cover a day that differs. The witness is the a4 case. P8's old-record case is a named limit.
- **A-5 (pin; P15).** `test_lodestar_lane_s_dates.py`: two pins move BY NAME, and the windows move to drawable dates
  (needs a lead note). R-D also ran only 93 of the 221 test files that name a changed thing: the same risk stands for the
  other ~110 not run.
- **NOTES.** The day is rounded (8.33 h); `d` heads `ed` values; the CI zlib dependence of the E-20 witness; the headed
  notice goes into the page's boot JSON exactly as `_restored_notices` does (the same mechanism; whether R-160's "never in
  the page's JSON block" means this block is the lead's reading).

## 3. UNVERIFIED (attacker)
The other ~110 non-browser and 15 browser test files that name a changed thing were not run by me. Not run either: DD's
StatusDate door for A-2 (DD is not built), the Compare page at the N3 edges (the same functions; not run), XML depth in
pptx_read / xlsx_read, 3.11 / 3.12, and Windows / macOS (the E-20 zlib question). R-D's run of T + M2 surviving was not
repeated. One OOM kill happened during a7 (W = 20,000, N = 100,000). It may have hit another agent's process; I did not
re-run at that size.
