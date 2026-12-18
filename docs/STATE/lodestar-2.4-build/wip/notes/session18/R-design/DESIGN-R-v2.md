# DESIGN-R v2 — lane R: the reader's and the record's robustness (session 18, lead A184; folder R-F, Opus 5.5)

Every agent of this session is Opus 5.5 (Fable spent until 2026-12-17 05:00Z): ADR-0564's Fable verifier is NOT met on
any step of this lane — its ADR says so in words. This is the COMPLETE design: it replaces DESIGN-R v1 (R-D) and folds
ATTACK-R (R-A). v1 and ATTACK-R stay as the record of what was tried and what fell (§11).

- T = `$B/wt/R` (detached ba09ff5), read-only, untouched (`git status --short` empty).
- v2 prototype: a COPY, `$B/scratch/R-F/proto` (T + `R-proto-v1.patch` + this fold; no `.git`), archive rebuilt there
  ("wrote lodestar/LODESTAR.pyz (1,966,710 bytes, 59 members)"). Patch: `$B/lanes/R-design/R-proto-v2.patch`
  (applies to ba09ff5; LODESTAR.pyz not in it: REBUILD NEEDED at each carry-in).
- Every number below was printed by a command run by R-D, R-A or R-F in THIS container; the command and the line are in
  `$B/notes/R-D.md`, `R-A.md`, `R-F.md`. Probes: `$B/scratch/R-{D,A,F}/probes/` (they go with the container; each is
  described in the notes well enough to re-create). "Archive as a program" = `python LODESTAR.pyz --no-browser
  --no-shortcut` driven over HTTP by `tests/lodestar/lodestar_probe.request` with `Sec-Fetch-Site: same-origin`.
- Operator-facing words are marked **(default words, the operator's to change)**.

## 0. The lane in one table (RED on T through the real door; GREEN on v2; 3.10 = 3.13 wherever the archive runs)

| item | RED on T (printed) | GREEN on v2 (printed) |
| --- | --- | --- |
| E-08-F2 | windows-1252 / ISO-8859-1 / Latin-1-under-UTF-8 / undeclared Latin-1 MSPDI: "Read …: 16 tasks" and 37-45 U+FFFD on the page (R-D r1_enc); `Caf� se�al` (R-A a12_enc) | the four refused "The file's bytes are not UTF-8 text…"; ASCII declared US-ASCII / ISO-8859-1 and BOM + ISO-8859-1 refused "The file declares a text encoding other than UTF-8…"; UTF-8 (any case), no declaration, a declaration without an encoding, spaces round the name: read, `fffd=0` |
| E-11-F1 | Compare page and workbook: `Prior Phase (Text2)` over PRIOR values whose file heads Text2 "Stage"; no word | `Prior Stage (Text2)` / `Current Phase (Text2)`; page notice "Fields headed differently" naming the pair; two files that head a field ALIKE get NO notice, whatever their days (A-4 fixed: R-F a4 "NOTICE: []") |
| E-11-F2 | `9.5 d` beside `7.6 d` for ONE stored 4,560 minutes (8 h vs 10 h day), no day named | headings `Prior Duration (d = 8 h)` / `Current Duration (d = 10 h)` on page, workbook and the slide's extras run; values unchanged |
| E-20-F1 (TEETH) | E-20's M2 (the reader calls `date.fromisoformat("20270101")`) survives T's `test_lodestar_py310.py` ("11 passed") | the new schedule witness FAILS by name on M2; green on v2; it now compares each PowerPoint / workbook by its MEMBERS (zlib-independent, P9) |
| R-110 D1 | a record nested 1,100+ deep: 3.13 restores, 3.10 "the record is not JSON" (false) | both: "…: the record is nested deeper than any LODESTAR record." |
| R-110 D2 | alt text ≥ 1,100 deep: HTTP 500 on 3.10 (record present or not); `/api/title` 3,000 deep: 500 on 3.10; PDF attachment 1,100 / 3,000 deep: 500 on 3.10 (R-A a9) | no 500 at any of the four sites, both interpreters |
| D1/D2 regression A-1 (v1 created it) | — (T answers at once) | v1's scan was QUADRATIC (200 KB record, 60 KB API body, PDF: no answer, lock held); v2's linear scan: 303 / 400 in 0.0 s at every door, 3.13 and 3.10 (R-F attack_v2.log) |
| R-110 H1 | row number 10**400: restored, then the workbook export never answers and `/quit` times out | "…: the record's list rows are numbered outside a sheet's rows." (1,048,577, 0, `true`, 10**400) |
| H1 same class A-3 | a 60 KB record (row 2 20,000 cells wide, last row 100,000): restore 303, export OOM-killed (R-A a7) | "…: the record's list rows are wider than a sheet" (> 16,384 cells) / "…make a larger sheet than LODESTAR reads" (last row × widest > 20,000,000) — 422 at the export, 0.0 s |
| R-110 N3 | window control or record window ending 9999-12-31: page, state, PPTX, PDF, XLSX all 500 | refused / not taken; 0 HTTP 500 |
| N3 same class (lists, risks, schedules) | Excel list 12/31/9999, 7/15/9999, 0001-01-01; a schedule task in 9999: every door 500 | the row skipped by name; the schedule refused at the door |
| N3 same class A-2 (v1 left it open) | list ending 9998-12-31 + data date 9999-06-30: control -> [500 x5]; record `today` -> [500 x5]; `/api/preview` -> 500 (R-F, T archive) | control refused "Data date not applied — a slide draws dates from 0002-01-01 to 9998-12-31 only." [200 x5]; record refused by name, untouched; preview not taken (200) |

Census (no committed value may move): `lodestar.intake.take` (sniff + the bridge's live Java conversion of 29 `.mpp` +
`read_mspdi` + v2's intake check) over R-A's population of every tracked `.xml` / `.xml.gz` / `.mpp` with a `<Project>`:
T 71 READ, v2 71 READ, `diff` empty but for the 29 converter-path lines that name the tree (R-F, census_T/P.txt). The
carriers (117 tracked .xlsx/.pptx/.pdf through `read_list` and `restore_export`) were identical T vs v1 (R-A a10); v2
changes no code `read_list` reaches, and no committed file carries a LODESTAR record — so every record door is held ONLY by
the hand-built witnesses below (named limit).

## 1. E-08-F2 — an MSPDI whose text is not UTF-8 is REFUSED BY NAME (R-89) — v1 unchanged, SURVIVED (R-A P1-P4)

**Measured red.** R-D r1_enc (archive, 3.10 + 3.13): A_cp1252 45 U+FFFD, B_latin1 37, C_latin1-under-UTF-8 37,
E_undeclared 37, each "Read <name>: 16 tasks." (a pass toast); R-A a12_enc (own bytes, `intake.take`): `Caf� se�al`.
**Seam.** `reports/schedule_read.py::_parse_document` — the ONE door (`lodestar/intake.read` -> `read_mspdi`, grep: the
only caller in `src/`; intake sniffs by bytes, so ADR-0558's ".mpp-named XML" class does not exist in LODESTAR).
**Fix.** (1) strict `data.decode("utf-8-sig")`; `UnicodeDecodeError` -> `ScheduleError(NOT_UTF8_REFUSED)`; (2)
`parser.XmlDeclHandler = _refuse_other_encoding` — expat's OWN reading of the declaration (no regex; one traversal, R-117's
lesson); measured to report the declared name with `Parse(str)`, identically on 3.10.20 / 3.13.18; any `encoding` whose
`.upper() != "UTF-8"` -> `ScheduleError(OTHER_ENCODING_REFUSED)`; `None` (no encoding named) is UTF-8 (XML 1.0 §4.3.3).
Order: strict decode first (a Latin-1 file that also declares Latin-1 gets the "bytes" sentence).
**Words (default words, the operator's to change):** NOT_UTF8_REFUSED "The file's bytes are not UTF-8 text, so its
letters cannot be read as written; an MS Project XML file is read as UTF-8 only. Save it as XML again from MS Project,
which writes UTF-8." · OTHER_ENCODING_REFUSED "The file declares a text encoding other than UTF-8; an MS Project XML file
is read as UTF-8 only. Save it as XML again from MS Project, which writes UTF-8." Nothing of the file is echoed (LAW 1).
**Docstrings made true** (builder): the module docstring's "decoded as UTF-8 … a byte that is not UTF-8 replaced …" and
`_parse_document`'s; "Where this module refuses MORE than the product" gains the two (the product's twin is #748 /
ADR-0558, unmerged, POLARIS paused — named, not touched).
**Witnesses (new `tests/reports/test_schedule_read_encoding.py`; fixtures built in code from `schedule_page.schedule()`,
never a file under `tests/fixtures/`):** W1 the four garbling forms refused by the exact sentence (red on T: read, U+FFFD);
W2 the same through the real upload door (in-process server), session untouched (red on T); W3 lower-case `utf-8`, no
declaration, a declaration without encoding, `encoding = "UTF-8" ` with spaces, UTF-8 BOM: READ, names right (green on T
too — the over-refusal guard); W4 every tracked `<Project>` XML still reads (42 today).
**Mutants (each red BY NAME):** E8-M1 `errors="replace"` back (W1/W2); E8-M2 the handler not set (ASCII ISO-8859-1, BOM +
ISO-8859-1: W1); E8-M3 a case-sensitive compare (W3's `utf-8`); E8-M4 `not startswith("UTF")` (UTF8 / UTF-16 declared over
UTF-8: W1). (R-D built and ran the fix; these four mutants are DESIGNED, not yet run — the builder runs each red.)
**Files:** `reports/schedule_read.py` (`NOT_UTF8_REFUSED`, `OTHER_ENCODING_REFUSED`, `_refuse_other_encoding`,
`_parse_document`, docstrings); the new test module. 3.10: `bytes.decode` + a pyexpat attribute present on 3.10 (measured).

## 2. E-11-F1 — each side headed by ITS OWN file's label; the page says where the FILES differ (R-91)

**Measured red.** R-D r2_e11 (archive, 3.10 + 3.13): PRIOR Text2 alias "Stage", CURRENT "Phase": page headers and the
workbook's "Compared items" headers `['Prior Phase (Text2)', 'Current Phase (Text2)', …]` over PRIOR's values; no word.
Same class (R-D r4_take): "Use the PRIOR schedule's fields" and the drop's automatic start copy lane / include / extras BY
KEY with no word that the files head them differently.
**Seams.** `reports/onepager_compare.py` (`CompareDoc.prior_extra_fields`, LAST field, default `()`; `compare()` passes
`prior.extra_fields`; `extras_headers(fields, prior_fields=())`) — two callers: `compare_tableset` (workbook) and
`web/lodestar_studio.py::_compare_rows` (the page's DATA drawer). `web/lodestar_schedule.py::differently_headed` and
`web/lodestar_studio.py::_headed_notices` (page only, added in `page_model` after `_restored_notices`).
**v2 change (A-4, FELL in v1: the notice fired on LODESTAR's own day suffix).** `differently_headed` compares each side's
FILE labels via NEW `_file_labels(doc)`: a document holding its file -> `chosen_labels(doc)` (read from the file: lane,
include, extras, no day); a RESTORED document -> its recorded extras' labels with the day `_headed` adds taken off
(`_DAY_SUFFIX`, one regex beside `_headed`, so writer and reader of the suffix sit together); a restored document's lane /
include labels are not recorded, so those are not compared. Measured: both files "Phase", days 480 / 600 -> `NOTICE: []`
(was the false pair); PRIOR "Stage" -> `PRIOR “Stage (Text2)” — CURRENT “Phase (Text2)”`; workbook headers unchanged.
**Words (default words, the operator's to change):** title "Fields headed differently"; text "LODESTAR pairs a field of
the two files by MS Project's field number, not by its name. These fields are headed differently in the two files, so
check that each holds the same thing on both sides; every table heads each side's values with its own file's heading.";
items `PRIOR “…” — CURRENT “…”`. Now TRUE in every case it fires (A-4's case no longer fires).
**Witnesses:** W5 the two-file Compare ("Stage" / "Phase") through the in-process server: drawer headers, workbook
headers, notice (red on T); W6 after "Use the PRIOR schedule's fields" is PRESSED on such a pair, the notice names it (red
on T); W7 two files that head every field alike — including a duration under an 8- and a 10-hour day — show NO notice
and today's headers byte-for-byte for non-duration fields (W7 is the A-4 witness: red on v1, green on T and v2); W7b
(in-process, R-F f3_witness "W-A4"): `differently_headed(alike 8 h, alike 10 h) == ()` and Stage/Phase gives one pair.
**Mutants:** F1-M1 `extras_headers` ignores `prior_fields`; F1-M2 `compare()` does not pass `prior.extra_fields`; F1-M3
`_headed_notices` not added to `page_model`; F1-M4 `differently_headed` compares extras only (Text1 renamed: no notice);
F1-M5 it skips lane / include; F1-M6 (A-4) `_file_labels` replaced by the headed `extra_fields` -> W7 / W7b red (RUN by
R-F: mut/A4 "FAIL W-A4 alike files, two days: no pair"). F1-M1..M5 are designed, run by the builder.
**Named limit (P8):** a PRIOR restored from a record written BEFORE this lane carries extras labels with no day: its
column heads "Duration" with no day named (the record does not say which day) — said in the ADR, not built.
**LAW 1:** the prior's labels already leave in its record and stand on its card; the notice is page only and rides the page's
boot JSON exactly as `_restored_notices` does (R-160's "never in the page's JSON block" is read by R-F as the RECORD's
JSON block, not the page model — a reading, flagged as Q6 for the lead).
**Files:** `reports/onepager_compare.py`, `web/lodestar_schedule.py` (`_headed`, `_DAY_SUFFIX`, `_file_labels`,
`differently_headed`, `import re`), `web/lodestar_studio.py` (`HEADED_DIFFERENTLY`, `_headed_notices`, `page_model`,
`_compare_rows`).

## 3. E-11-F2 — a duration extra's heading names the day it is counted in (R-91) — v1 unchanged, SURVIVED (R-A P7)

**Measured red.** E-11-v2's case: `9.5 d` / `7.6 d` for one 4,560-minute task, no day anywhere (R-D r2_e11).
**Seam.** `reports/schedule_read.py::_shown_day` (the `declared_minutes_per_day or minutes_per_day` expression, once; used
by `_show_duration` too) and `duration_day(schedule, key)` -> `"d = 8 h"` for every duration kind `display()` shows in
`d`, `""` otherwise; `web/lodestar_schedule.document` heads each extra `"{label} (d = 8 h)"` (`_headed`) in
`doc.extra_fields`. So the heading reaches both pages' drawers and workbooks, each Compare side (its own day), the record
(`rec["extras"]`, so a restore keeps it) and the slide's extras run (" · Duration (d = 8 h) 9.5 d") — Q3.
**Words (default words, the operator's to change):** `(d = 8 h)`.
**Witnesses:** W8 E-11-v2's case A (MinutesPerDay 600) and case B (a 10-hour calendar with the option at 8: the heading
names 8 h) on the page, the workbook and the deck's slide text (red on T); W9 a non-duration extra's heading unchanged.
**Mutants:** F2-M1 `duration_day` returns `""`; F2-M2 it reads `minutes_per_day` instead of `_shown_day` (case A red);
F2-M3 the day put into `display()`'s value (W8's values pin red). Designed; the builder runs each red.
**NOTES (R-A, not findings):** a 500-minute day is headed `d = 8.33 h` (499.8 min: two decimals, as MS Project's own
option shows it); a task in elapsed format under that heading shows `3.17 ed` (its own 24-hour unit, unchanged) — Q13.
**Files:** `reports/schedule_read.py`, `web/lodestar_schedule.py`.

## 4. E-20-F1 — a SCHEDULE is read on Python 3.10 by a test CI runs

`tests/lodestar/test_lodestar_py310.py` (CI's `lodestar-py310` job, three OSes, a skip = a failure) gains
`test_a_schedule_is_read_and_exported_alike_on_python_3_10` (the shipped archive on the 3.10 and on the test's own
interpreter, the same requests: the synthetic schedule + one Duration uploaded, mapped by the page's form, `/api/state`,
the PPTX, the XLSX; then the committed golden `Large_Test_File2.mspdi.xml.gz` uploaded: "is a schedule of 2,125 tasks")
and its twin `test_mutation_a_3_11_behaviour_in_the_reader_fails_the_schedule_run_on_3_10` (E-20's M2 built by the real
builder; the 3.10 run answers differently).
**v2 change (R-A P9 NOTE):** the witness digests a PowerPoint or a workbook by its MEMBERS (each name and the sha256 of its
decompressed bytes), never the zip's own bytes — two interpreters may link two zlib builds whose deflate output differs
(here 1.3 vs 1.3.2 happened to agree; CI's macOS / Windows runners are UNVERIFIED). The state JSON is still compared by
its bytes. Measured on v2: see §8 (the battery's `test_lodestar_py310.py` line).
**Files:** that test file only.

## 5. R-110 D1 / D2 — one JSON, one answer: a nesting bound checked before any parser recurses

**Measured red.** R-D r5_deep, R-A a9_pdf (archive, 3.10 + 3.13): record 1,100-5,000 deep — 3.13 restores, 3.10 "not
JSON"; alt text ≥ 1,100: 3.10 HTTP 500; `/api/title` 3,000: 3.10 500; PDF attachment 1,100 / 3,000: 3.10 500.
**Seams (four).** `reports/session_payload.parse_payload`, `reports/pptx_read._record`, `reports/pdf_read._is_payload`,
`lodestar/server.py::_json_body`; each checks `session_payload.json_too_deep(text)` FIRST (`MAX_JSON_DEPTH = 64`) and
also catches `RecursionError`. The record -> `PayloadError(TOO_DEEP)` "the record is nested deeper than any LODESTAR
record" **(default words)**; an alt text -> not a record (counted by `read_pptx`'s note); a PDF attachment -> not the
payload; the API -> 400 "the request body is not JSON". The writer nests a record ~6 deep (a real list deck: 7).
**v2 change (A-1, FELL in v1 — PRODUCT created by the fix).** v1's token `"[^"\\]*(?:\\.[^"\\]*)*"|[\[\]{}]` restarts
at every quote of an UNTERMINATED string: quadratic (32,001 characters 3.4 s; 200 KB record, 60 KB API body, PDF
attachment: no answer, the lock held). v2 makes the closing quote optional: `"[^"\\]*(?:\\.[^"\\]*)*"?|[\[\]{}]`. A
well-formed string ends at its first unescaped quote either way, so a JSON text's verdict cannot move. Measured (R-F
f1_regex.py, 3.13.18 and 3.10.20): 8 MiB adversarial texts — `[]` pairs 1.20 s / 1.08 s, `"` only 0.86 / 0.88 s,
unterminated escaped quotes 0.37 / 0.46 s, `"a\`+newline 0.66 / 0.53 s; vs an INDEPENDENT oracle (json.loads under a
raised recursion limit, then the parsed object's depth) on 3,000 random well-formed documents: 0 differ; old vs new on
20,000 random short texts: 557 differ, 0 of them valid JSON. Through the doors (attack_v2.log, 3.13 and 3.10): record
200,020 characters 303 "not JSON" in 0.0 s; `/api/title` 60,001 B 400 in 0.0 s; PDF quotes 303 in 0.0 s.
**Residual (measured, extrapolated end to end):** the scan is a constant factor slower than `json.loads` on bracket-dense
text — `pdf_read._is_payload` on one 32 MiB attachment (its `MAX_PAYLOAD_BYTES`): valid bracket-dense T 1.48 s / v2
4.63 s; `[]` pairs T 0.02 s / v2 4.33 s (R-F f1b). With `MAX_CANDIDATES` 64 a crafted PDF could hold the lock ~5 min on v2
(~95 s on T) — EXTRAPOLATED, not run. An all-C scan measured only 1.1-2.7x faster (f1c, 0 verdict differences): not
adopted. Q14.
**Witnesses:** W10 (in `test_lodestar_py310.py`) a real export's record with a 1,100-deep value: ONE answer on 3.10 and
this interpreter (red on T); W11 a record-less deck with a 3,000-deep alt text: no 500 on either (red on T's 3.10); W12
the API body 3,000 deep: 400 on both (red on T's 3.10); W13 the bound's edges in-process (64 read, 65 refused, a bracket
inside a string not counted, an escaped quote inside a string); W14 a PDF whose attachment is 1,100 / 3,000 deep: no 500 on
3.10 (red on T: R-A a9); **W15a (A-1)** `json_too_deep` on a 200 KB unterminated escaped-quote run returns within 2 s, and
the restore / API / PDF doors answer it within a bound (red on v1; green on T and v2).
**Mutants:** D-M1 the check removed from `parse_payload` (W10); D-M2 from `pptx_read._record` (W11); D-M3 from
`_json_body` (W12); D-M4 `MAX_JSON_DEPTH = 5000` (W10); D-M5 strings not skipped (W13); D-M6 from `pdf_read` (W14);
**D-M7 (A-1)** the closing quote required again (W15a red: RUN by R-F, mut/A1 "FAIL W-A1 scan 200 KB unterminated <2s").
**Files:** `reports/session_payload.py` (`MAX_JSON_DEPTH`, `_JSON_TOKEN`, `TOO_DEEP`, `json_too_deep`, `parse_payload`),
`reports/pptx_read.py`, `reports/pdf_read.py` (each imports `json_too_deep`; no cycle: session_payload imports neither),
`lodestar/server.py::_json_body`.

## 6. R-110 H1 — a record's rows are rows of a sheet, or the record is refused by name (+ A-3, Q15)

**Measured red.** R-D r6_rows: row number 10**400 restored, then `GET /export/xlsx/onepager` NO ANSWER in 25 s and
`/quit` timed out (the one lock held); 1,048,577 / 0 / `true` taken silently. R-A a7 (A-3, the same class through the
WIDTH): a 60 KB record (row 2 20,000 cells, last row 100,000) restored, export OOM-killed; W1000 x N4000 4.7 s, 10 MB —
linear in rows x width on T and v1 alike: `_rows_table` pads every row 1..last to the widest (at least five).
**Seam.** `reports/session_payload._check_rows` (every carrier's record passes it: `parse_payload` for lists and the risk
register). `reports/xlsx_read` gives its bounds public names, one source: `LAST_ROW = 1_048_576` (`_MAX_ROWS = LAST_ROW`),
`LAST_COLUMN = 16_384` (`_MAX_COLUMNS = LAST_COLUMN`), `MAX_PADDED_CELLS = 20_000_000` (`_MAX_PADDED_CELLS`).
**Fix.** (a) H1 (ruled): `isinstance(row[0], bool) or not 1 <= row[0] <= LAST_ROW` -> "the record's {what} rows are
numbered outside a sheet's rows". (b) A-3 (Q15, default yes): a row wider than `LAST_COLUMN` -> "the record's {what} rows
are wider than a sheet"; the grid the export builds, `last row x max(5, widest)`, over `MAX_PADDED_CELLS` -> "the record's
{what} rows make a larger sheet than LODESTAR reads" **(default words)**. Measured (R-F f2_words, 3.13 = 3.10): 10**400 /
`true` -> numbered outside; width 16,385 -> wider; 16,379 x 1,222 (20,015,138) refused, 16,379 x 1,221 read; 20 x
1,048,576 refused, 19 x 1,048,576 read. Through the doors (attack_v2.log): W20000 x N100000 refused, export 422 0.0 s;
W1000 x N4000 restored, export 4.1 s. **AT THE BUDGET** (16,379 x 1,220 = 19,983,380 cells): export 200, 50,192,708 B in
22.7 s, peak RSS ~3.0 GB (ps) — bounded, but heavy: the budget is the workbook door's own number, and Q15 says so.
**Residual (NOT built, Q7):** a REAL workbook with a stray cell at Excel's row 1,048,576 uploads (the workbook door sums
each row's own width) and its workbook export builds the dense restore sheet: width 5 -> 10.8 s, 13.7 MB (R-D r6b);
wider rows scale linearly (by the same arithmetic as A-3; not run wider).
**Witnesses:** W15 a real deck's record with row 2 renumbered 10**400: refused, session untouched (on T restored and the
export never answers — the test bounds it with a timeout); W16 1,048,577, 0, `true` refused; 1,048,576 restored (the
edge); **W16b (A-3)** parse-level only, never an export: width 16,385 refused; 20 x 1,048,576 refused; 19 x 1,048,576
read (red on T: parsed).
**Mutants:** H-M1 the row bound removed (W15 times out: red by name); H-M2 bool allowed (W16 `true`); H-M3 `<` for `<=`
at the top (W16's edge); **H-M4 (A-3)** the grid check removed (W16b red: RUN by R-F, mut/A3 "FAIL W-A3 grid 20x1048576
refused"); H-M5 the width check removed (W16b's 16,385). H-M1..M3, M5 designed; the builder runs each red.
**Files:** `reports/session_payload.py` (`_check_rows`, the import), `reports/xlsx_read.py` (the three public names).

## 7. R-110 N3 — a date no slide can draw is refused where it ENTERS, at every door (+ A-2: the data date)

**Mechanism (read, then run).** `reports/onepager.py::plot_window` (callers `build_layout`, `build_compare_layout`)
widens the span to whole months and to the data date when it lies within 183 days of the data; the timescale's YEAR BAND
then builds `date(year + 1, 1, 1)` for every year of the span — any plotted day of year 9999 raises "year 10000 is out of
range" (R-A a3b_trace: `timescale` `ye = min(dt.date(yb.year + 1, 1, 1), t1)`). Measured edges: window end 9998-12-31
draws; 9999-01-01 and later raise; 0001-01-01 raises.
**Fix.** `reports/onepager.py`: `FIRST_DRAWN = 0002-01-01`, `LAST_DRAWN = 9998-12-31`, `can_draw(*days)`, `OUTSIDE_DRAWN`
"a slide draws dates from 0002-01-01 to 9998-12-31 only" **(default words)**. `can_draw` is checked where a READ date
BECOMES something drawn — never inside `parse_date` (v1 QC-3: `parse_date` also tells a header row from a data row,
`onepager_risks.py`; a far date must still count as a date there). The doors:
- the list's row reader (both layouts, after `start, finish = span`): "row 3 (…): a date — a slide draws …; skipped";
- the risk register's row (`onepager_risks`): the same words; skipped;
- `web/onepager_actions.parse_window` (the window control): "Date window not applied — a slide draws …";
- `session_payload`: a schedule record's rows refused by name; the record WINDOW not taken (R-96's rule for an unreadable
  window; its "say so" is already backlog);
- `lodestar/intake.read`: a schedule holding a task date — **or (v2) a status date** — outside: "<name> was not loaded: it
  holds a date no slide can draw — a slide draws …" (MS Project writes no date past 2149; committed tasks 2012..2029).
- **v2 (A-2, FELL in v1: "the data date needs no bound" was measured only for a data date MORE than 183 days past the
  data):** the DATA DATE is a drawn date too — `onepager_actions.set_today` (both pages' control): "Data date not applied
  — a slide draws dates from 0002-01-01 to 9998-12-31 only." (the setting unchanged); `server._preview` (`/api/preview`):
  a proposed data date outside is NOT TAKEN, as one not read (the preview answers 200 at the session's own date);
  `session_payload.restore_payload` (every carrier's record `today`): `PayloadError(DATA_DATE_UNDRAWN)` "the record's
  data date is outside the dates a slide draws (a slide draws dates from 0002-01-01 to 9998-12-31 only)", judged BEFORE the
  session is touched (E-14-F1's order) — measured "untouched True" on 3.13 and 3.10.
**Measured on v2** (attack_v2.log, archive, 3.13 and 3.10 identical): list 9998-10-01..9998-12-31 + control 9999-06-30 /
9999-01-01 -> refused, doors [200 x5]; 9998-12-31 and 0002-01-01 applied, doors 200; record `today` 9999-06-30 -> refused
(nothing restored), 9998-12-31 restored [200 x5]; preview 9999-06-30 -> 200. Red on T (R-F, T's archive): control ->
[500 x5]; record -> [500 x5]; preview -> 500.
**For lane DD (cross-lane, Q10b):** DD makes the file's StatusDate the drawn data date and adds a record key
`status_date`. v2's intake check closes the FILE door (a StatusDate outside refuses the file). DD's RECORD key is a new
data-date door: R4 builds AFTER DD's carry-in (§9) and adds `can_draw` to it with `DATA_DATE_UNDRAWN`'s rule (DD-A2
measured on DD's prototype: '9999-12-31' ACCEPTED in that key). DD-F2's notes took v1's "the data date needs no bound" as
settled — it FELL (A-2); the lead should tell DD's builder.
**Witnesses:** W17 the window control 2027-01-01 -> 9999-12-31 (page 500 on T); W18 the record window (a real export,
window edited) — the page after the restore (500 on T); W19 an Excel list with 12/31/9999 (500 on T); W20 a schedule with
Finish 9999-12-31 (500 on T); W21 the edges: 9998-12-31 and 0002-01-01 draw (200), 9999-01-01 and 0001-12-31 refused;
**W22 (A-2)** list ending 9998-12-31 + data date 9999-06-30 through (a) the control, (b) the record `today`, (c)
`/api/preview` — each 0 HTTP 500 on v2 (red on T: [500 x5], [500 x5], 500); **W23 (A-2)** a schedule whose StatusDate is
9999-03-01: refused at intake (green on T only by accident — T reads it; red becomes visible once DD draws it).
**Mutants:** N-M1 the list row's check removed (W19); N-M1b `parse_window`'s (W17); N-M2 `_window`'s (W18); N-M3 intake's
task check (W20); N-M4 `LAST_DRAWN = 9999-12-31` (W21); N-M5 the record rows' check (a schedule record with 9999: 500);
N-M6 the risk row's check (a risk dated 12/31/9999: 500); **N-M7a/b/c/d (A-2)** the control's / the record today's / the
preview's / intake's status-date check removed -> W22a / W22b / W22c / W23 red (ALL FOUR RUN by R-F, mut/A2a-A2d, each
"FAIL W-A2x" by name).
**Files:** `reports/onepager.py` (constants, `can_draw`, the list row), `reports/onepager_risks.py`,
`web/onepager_actions.py` (`parse_window`, `set_today`), `reports/session_payload.py` (`DATA_DATE_UNDRAWN`, the schedule
record's rows, `_window`, `restore_payload`'s data date), `lodestar/intake.py`, `lodestar/server.py` (`_preview`).
`reports/onepager.py` and `reports/onepager_risks.py` are SHARED with POLARIS²'s One-Pager (Q8).

## 8. Pins that move, measured on v2

**Population.** 268 non-browser test files that name a changed thing (R-A's 221 `all_pin.txt` ∪ a grep of v2's new names:
`set_today`, `/api/preview`, `_preview`, `_check_rows`, `differently_headed`, `chosen_labels`, `lodestar.intake`,
`status_date`, the xlsx_read bounds, `_rows_table`, `restore_payload`, `parse_payload`, `json_too_deep`, `extras_headers`,
`duration_day`, `read_mspdi`, `parse_window`, the today routes), ONE file per pytest on v2, `LODESTAR_PYTHON310` set
(`$B/scratch/R-F/pins_v2.log`, done 17:26Z): **268 files, 6,755 passed**; the reds, each judged:

| test (by name) | why it moves | move (each a lead note: anti-weakening) | in the v2 patch? |
| --- | --- | --- | --- |
| `tests/reports/test_schedule_read.py::test_a_bad_value_where_the_product_passes_over_it_refuses_nothing[a declared encoding, which the product does not read]` and `[a byte that is not UTF-8, which the product replaces]` | R-89 overrules G14 for exactly these two | the two cases leave `_G14_READ_BY_BOTH` and become REFUSALS asserted by the exact sentence | no (builder R1) |
| `…::test_bytes_that_are_not_a_schedule_are_refused_by_name[<?xml version="1.0" encoding="no-such-code"?><Project/>-no usable project start]` and `[… encoding="utf-7" …]` | refused earlier, by the true reason | expected sentence -> `OTHER_ENCODING_REFUSED` | no (R1) |
| `…::test_a_declared_encoding_is_not_read_and_a_byte_that_is_not_utf_8_is_replaced` | pins the very garbling E-08-F2 is | renamed `…_is_refused_by_name`; the product's twin stays as the stated contrast | no (R1) |
| `tests/lodestar/test_lodestar_intake.py::test_utf_16_with_no_mark_is_refused_by_name_never_read[le]` / `[be]` | its premise line "the reader READS it and garbles" — the reader now refuses it | `pytest.raises(ScheduleError, match=…not UTF-8 text…)`; the test's claim (the sniff refuses first) unchanged | no (R1) |
| `tests/lodestar/test_lodestar_schedule.py::test_a_duration_extra_is_shown_by_display_g35s_named_exception` | `doc.extra_fields == (("std:Duration", "Duration"), …)` | `"Duration (d = 8 h)"`; the values (`1.88 d`) do not move | no (R3) |
| `tests/lodestar/test_lodestar_lane_s_dates.py` (R-A P15; R4): `::test_this_interpreter_answers_every_case_as_written_by_hand`, `::test_python_3_10_gives_the_same_answer_as_this_interpreter`, and the ids `test_a_record_data_date_of_the_shape_is_restored[0001-01-01]` / `[9999-12-31]` | the probe's window ends 9999-12-31 and the shape's edges are 0001-01-01 / 9999-12-31 — no slide draws them (N3 + A-2) | `_THE_SHAPE`'s edges -> 0002-01-01 / 9998-12-31 (ids move BY NAME), the probe's window end -> 9998-12-31; NEW `_UNDRAWN` (0001-01-01, 0001-12-31, 9999-01-01, 9999-12-31) in both interpreters' probe with the hand-written answer `X DATA_DATE_UNDRAWN` / window `None`, and NEW `test_a_record_data_date_no_slide_can_draw_is_refused_by_name_and_touches_nothing[4]`. No valid-shape answer set to None; no case dropped. MEASURED: v2 43 passed; T 6 failed (the 4 new + both cross-interpreter tests); mut/A2b the same 6 by name; mut/S94 (R-94's shape check removed) 12 failed by name — R-94's teeth kept | YES (written, R4) |

**Environment-only, not pins (each also measured on T):** `tests/installer/test_installers.py` 5 — four `git rev-parse` /
`git ls-files` exit 128 (a copy has no `.git`; on T 72 passed 3 skipped) and `test_embedded_wheel_is_in_lockstep_with_the_
source_tree` (any src change: the lead's rebuild); `tests/reports/test_pdf_export.py` 2 pdfdetach (T: the same 2 failed,
the named environment reds); `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_013…` (no `.git`; T 1 passed 16
xfailed). `tests/lodestar/test_lodestar_pyz.py` passes on v2 only because its archive was rebuilt in the copy: the builder
sees the lockstep red until the lead rebuilds (REBUILD NEEDED).
**Green on v2, among others:** `test_lodestar_py310.py` 13 passed (the two new E-20 tests, with member digests),
`test_onepager_deck_exports.py` 30 (the F3 digests: no duration extra in its cases), `test_onepager_deck.py`,
`test_session_payload*.py`, `test_onepager_window*.py`, `test_onepager_risks.py`, `test_lodestar_restore_api.py`,
`test_lodestar_studio_api.py`, `test_lodestar_schedule_card.py` (24), `test_onepager_date_runs.py` (92).
**Browser subset (14 of the 30 browser-touching files, chosen as those a v2 change can reach on screen):**
ALL GREEN on v2 (`$B/scratch/R-F/browser_v2.log`, done 17:43Z, chromium-headless-shell 158): studio_schedule_controls 51, lane_s_doors 18, progress_page 83, schedule_card_browser 13, schedule_page_browser 162, studio_browser 80, progress_browser 45, page_space_browser 76, onepager_links_resume 29, audit tst 3 passed 2 skipped 7 xfailed, audit ui 2 xfailed, web deck_render 18, lodestar deck_browser 13, web onepager_deck_browser 63 — 654 passed, 0 failed. NOT RUN (UNVERIFIED): the other 16 browser-touching files (POLARIS pages whose code v2 reaches only through `onepager.py` / `onepager_risks.py`: analysis / path row windowing, axis titles, chartframe, dd_line, dom captions, integrity diagram, margin design, print guard non-chromium, r12 toolbar, render throw, sra grid, timescale dialog / zoom, trend design, wbs drill) — the builder runs them.

## 9. Files owned and the order of sub-stages

| sub-stage | items | src files (functions) | tests | overlap (MEASURED: v2 patch dry-run on DD-v2 / P-v3, §R-F notes) |
| --- | --- | --- | --- | --- |
| **R1 reader** | E-08-F2, E-20-F1 | `reports/schedule_read.py` (`NOT_UTF8_REFUSED`, `OTHER_ENCODING_REFUSED`, `_refuse_other_encoding`, `_parse_document`, docstrings) | NEW `tests/reports/test_schedule_read_encoding.py`; `tests/lodestar/test_lodestar_py310.py` (E-20 witness + twin); pins in `tests/reports/test_schedule_read.py` (5), `tests/lodestar/test_lodestar_intake.py` (2) | none with DD or P (applies clean on both) |
| **R2 record** | D1, D2 (+A-1), H1 (+A-3) | `reports/session_payload.py` (`MAX_JSON_DEPTH`, `_JSON_TOKEN`, `TOO_DEEP`, `json_too_deep`, `parse_payload`, `_check_rows`, the xlsx_read import), `reports/pptx_read.py` (`_record`), `reports/pdf_read.py` (`_is_payload`), `reports/xlsx_read.py` (`LAST_ROW`, `LAST_COLUMN`, `MAX_PADDED_CELLS`), `lodestar/server.py` (`_json_body`, its import) | `test_lodestar_py310.py` (W10-W12: SAME file as R1 -> R1 and R2 are ONE builder); a new `tests/reports/test_session_payload_bounds.py` (W13, W15a, W15, W16, W16b); W14 (PDF) beside the PDF restore tests | DD-a edits OTHER functions of session_payload, P edits server.py `STATIC_ASSETS`: every R2 hunk applies on top of DD-v2 and of P-v3 (offsets / fuzz only) |
| **R3 headings** | E-11-F1 (+A-4), E-11-F2 | `reports/onepager_compare.py` (`CompareDoc.prior_extra_fields`, `compare`, `extras_headers`, `compare_tableset`), `reports/schedule_read.py` (`_shown_day`, `duration_day`, `_show_duration`), `web/lodestar_schedule.py` (`document`'s extras line, `_headed`, `_DAY_SUFFIX`, `_file_labels`, `differently_headed`), `web/lodestar_studio.py` (`HEADED_DIFFERENTLY`, `_headed_notices`, `page_model`, `_compare_rows`) | pin `tests/lodestar/test_lodestar_schedule.py` (1); W5-W9 in a new `tests/lodestar/test_lodestar_compare_headings.py` | `page_model`'s notices line CONFLICTS with DD-v2 (DD W6's notice): FAILED hunk measured -> AFTER DD. P edits one sentence in lodestar_studio.py elsewhere (applies clean) |
| **R4 dates** | N3 (+A-2) | `reports/onepager.py` (`FIRST_DRAWN`, `LAST_DRAWN`, `OUTSIDE_DRAWN`, `can_draw`, the list row), `reports/onepager_risks.py` (the risk row), `web/onepager_actions.py` (`parse_window`, `set_today`), `reports/session_payload.py` (`DATA_DATE_UNDRAWN`, the schedule record's rows, `_window`, `restore_payload`'s data date), `lodestar/intake.py` (`read`), `lodestar/server.py` (`_preview`, its import) | pin `tests/lodestar/test_lodestar_lane_s_dates.py` (§8); W17-W23 in a new `tests/lodestar/test_lodestar_drawn_dates.py` | `_preview`'s hunk CONFLICTS with DD-v2 (FAILED, measured); DD W4 edits `set_today`'s clear branch, DD W8 `restore_payload`'s data-date block (applied with offsets here, adjacent) -> AFTER DD; R4 then also bounds DD's record key `status_date` (Q10b) |

**Order (default, Q11):** R1 + R2 now — ONE builder, ONE worktree (they share `test_lodestar_py310.py`), files and
functions disjoint from DD and P (measured). R3 + R4 after DD's carry-in — ONE builder (their files are disjoint
except `reports/schedule_read.py`, which R3 edits and R1 already carried; R4 shares `session_payload.py` / `server.py`
only with the already-carried R2); two builders in sequence also work, one is simpler. Each with its two verify loops (Opus: Fable
spent). A NUMBERS / LAW 2 lane (E-08, E-11, N3): its second verifier is owed. The archive is rebuilt by the lead at each
carry-in (REBUILD NEEDED).

## 10. RULINGS THE LEAD MUST MAKE (yes / no, one decision each; my default in brackets; the measured reason beside it)

Carried from v1 (R-D's Q1-Q12; reasons re-checked):
- Q1 [yes] Refuse a declared US-ASCII / ISO-8859-1 over all-ASCII bytes too (R-89's words). Such a file reads right
  today; ADR-0558 (#748, unmerged) reads it; 42 of 42 tracked Project XML declare "UTF-8" (R-D r1_census).
- Q2 [yes] Refuse `UTF8` (no hyphen): not an IANA name; nothing writes it.
- Q3 [yes] The day goes into the extra's LABEL, so the slide's extras run and the record carry it too; [no] = table
  headings only (the slide then names no day).
- Q4 [yes] The drop's automatic "starts from the PRIOR schedule's fields" sentence stays counts-only (its LAW 1 comment);
  the page notice carries the headings.
- Q5 [yes] Default words as written in §1-§3, §5-§7 (the operator's to change at close-out).
- Q6 [yes] The headed notice may ride the page's boot JSON exactly as `_restored_notices` does: R-F reads R-160's "never in
  the page's JSON block" as the RECORD's JSON block (it was about exports / the record), not the page model. [no] would
  need a page-only channel no other notice has.
- Q7 [backlog] A REAL workbook with a stray cell at row 1,048,576: its workbook export builds the dense restore sheet
  (width 5: 10.8 s, 13.7 MB; wider rows scale linearly). Not this lane.
- Q8 [yes] N3 is fixed for the CLASS (list cells, risk rows, the window, the data date, the record, the schedule door);
  `reports/onepager.py` and `onepager_risks.py` are shared with POLARIS²'s One-Pager pages: a product behaviour change
  riding in #738, named in the ADR (as R-92 named lane X's).
- Q9 [yes] The range is 0002-01-01 .. 9998-12-31 (the narrowest that removes every measured 500), not MS Project's
  1984..2149 nor Excel's 1900..9999.
- Q10 [yes — FLIPPED from v1's no] Bound the DATA DATE too (typed, proposed, restored): v1's "no" FELL (A-2: a list ending
  9998-12-31 + data date 9999-06-30 -> [500 x5] through the control and the record, 500 through `/api/preview`, on T and
  on v1). [no] would need LAST_DRAWN <= 9998-07-01 or a year band that stops at 9998 (layout internals; not measured).
- Q11 [yes] Order: R1 + R2 now (one builder), R3 + R4 after DD's carry-in (§9: two DD conflicts MEASURED).
- Q12 [no] Do not put the other file's heading beside each field on the "Use the … schedule's fields" panel: it breaks the
  ruled pin P2V-2 by name (R-D measured, reverted). [yes] would move that pin's second assert BY NAME.
New in v2:
- Q10b [yes] The schedule door also refuses a file whose StatusDate no slide can draw (`intake.read`, v2), and R4 (after
  DD) bounds DD's new record key `status_date` the same way — because DD makes the StatusDate the drawn data date (DD-A2
  measured '9999-12-31' accepted in that key on DD's prototype). Census: 71 of 71 committed schedules unchanged. [no] would
  leave DD's two doors to DD's own builder (then DD's brief must say so).
- Q13 [no change] The heading's day stays in hours to two decimals (`d = 8.33 h` for a 500-minute day, as MS Project's own
  option shows it); an elapsed value keeps its own `ed` under that heading. [yes] would name minutes where the hours are not
  whole hundredths (`d = 500 min`).
- Q14 [backlog] The depth scan's constant-factor cost on a crafted PDF: one 32 MiB attachment T 1.48 s / v2 4.63 s; 64
  candidates ~5 min on v2 vs ~95 s on T (EXTRAPOLATED). Pre-existing class (R-110 H2's "a render quadratic / slow input"
  backlog); a faster all-C scan bought only 1.1-2.7x. [build now] would lower pdf_read's `MAX_PAYLOAD_BYTES` (32 MiB) to the
  record's own 8 MiB cap — a behaviour change of its own (a 9-32 MiB record attachment then reads "carries no LODESTAR slide"
  instead of "larger than any slide's").
- Q15 [yes] H1's ruled item widens to its second dimension (A-3): a record row wider than 16,384 cells, or a grid (last row x
  widest) over 20,000,000 cells, is refused by name — the workbook door's OWN numbers, one source. Measured cost at the
  budget: export 22.7 s, 50 MB, ~3 GB peak RSS. [no] leaves the measured OOM (a 60 KB deck) open.
- Q16 [yes] `test_lodestar_lane_s_dates.py` moves BY NAME (§8): the shape's edges move to 0002-01-01 / 9998-12-31, the window
  end to 9998-12-31, and the old edges 0001-01-01 / 9999-12-31 (+ 0001-12-31, 9999-01-01) become their own refused cases on
  both interpreters — no case dropped, no expected answer set to None for a valid shape (anti-weakening, R-A P15).

## 11. What fell, what survived, what replaced it (QC-3, recorded)

| premise | where | verdict | replaced by |
| --- | --- | --- | --- |
| bounding `parse_date` itself | R-D v0 | FELL (header detection) | `can_draw` where a read date becomes drawn |
| "the data date needs no bound" | R-D v1 §7, measured far-case only | FELL (R-A P14, R-F re-measured red on T) | the data date bounded at its three doors + the file's StatusDate (A-2) |
| the take-fields panel words | R-D v0 | FELL (ruled pin P2V-2) | page notice only (Q12) |
| "a flat scan, linear" (v1 regex) | R-D v1 §5 | FELL (R-A P11: quadratic, a new hang) | closing quote optional (A-1), verdict-equal on JSON by an independent oracle |
| "bounding the row NUMBER closes H1's class" | R-D v1 §6 | FELL (R-A P12: width x rows, OOM) | the width and grid bounds (A-3, Q15) |
| the notice's words are true | R-D v1 §2 | FELL (R-A P6: fires on the day suffix) | `_file_labels` (A-4) |
| the pin list is complete (8 pins) | R-D v1 §8 | FELL (R-A P15) | §8 re-measured on v2 over 268 files |
| E-20's oracle (zip bytes) | R-D v1 §4 | UNDECIDED (R-A P9: zlib) | member digests (v2) |
| E-08 mechanism / seam / words / one answer | R-D v1 §1 | SURVIVED (R-A P1-P3, own bytes, 3.10 = 3.13) | — |
| census: no committed schedule moves | v1, v2 | SURVIVED (R-A P4; R-F re-run on v2: 71 = 71) | — |
| D1 depth at four sites (PDF door) | R-D v1 §5 | SURVIVED for depth (R-A P10: PDF RED on T 3.10, fixed) | — |
| XML depth is not a D1 site | R-A P17 | SURVIVED (n up to 200,000 reads alike) | — |
| R1+R2 are file-disjoint from DD and P | R-D §9 (read) | SURVIVED by MEASUREMENT (R-F dry-run) | — |
| R3+R4 can run before DD | — | FELL by measurement (two FAILED hunks vs DD-v2) | after DD (Q11) |

## 12. UNVERIFIED (what would settle each)

- 16 of the 30 browser-touching files (§8 names them); every file that names a changed thing was run except those 16.
- The designed but not yet run mutants: E8-M1..M4, F1-M1..M5, F2-M1..M3, D-M1..M6, H-M1..M3 / M5, N-M1..M6 (R-D designed
  them; R-F ran only the seven v2 mutants A1, A2a-d, A3, A4). The builder runs each red BY NAME.
- 3.11 / 3.12; Windows and macOS (the E-20 witness on CI's runners settles the zlib question; the member digest removes it).
- The PDF door's worst case end to end (64 x 32 MiB candidates): extrapolated from one candidate (Q14).
- DD's `status_date` record key and DD's StatusDate default (DD is not built): W23 and Q10b's R4 item are owed after DD.
- The Compare page AT the N3 edges (both pages share `plot_window`; only the Timeline was run at the edges).
- A restored PRIOR from a pre-lane record names no day (P8): by reading, not run.
- The operator's real files: none of these items needs one (no committed or operator file reaches any of them).
