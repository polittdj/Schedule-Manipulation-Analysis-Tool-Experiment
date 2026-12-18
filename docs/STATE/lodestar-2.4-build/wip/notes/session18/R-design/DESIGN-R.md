# DESIGN-R v1 — lane R: the reader's and the record's robustness (session 18, lead A184; designer R-D, Opus 5.5)

Every agent this session is Opus 5.5 (Fable spent until 2026-12-17 05:00Z): ADR-0564's Fable verifier is NOT met here.
Tree T = `$B/wt/R` (detached ba09ff5), read-only and untouched (`git status --short` empty; my first probe left
`__pycache__` under T/src — untracked, ignored; every later run had PYTHONDONTWRITEBYTECODE=1). Prototype: a COPY,
`$B/scratch/R-D/proto2` (= `proto` + §7's reworked N3; `proto` is what the first pin batch measured) (its `.git` pointer removed so no git command could touch T's index), archive rebuilt there.
Patch: `$B/lanes/R-design/R-proto-v1.patch` (14 files, 694 lines, cut from proto2; `git apply --check` clean on ba09ff5; LODESTAR.pyz not in it:
REBUILD NEEDED). Every number below was printed by a command I ran; the command and the line are in
`$B/notes/R-D.md`. Probes: `$B/scratch/R-D/probes/` (gone with the container: each is described here well enough to
re-create). "The archive as a program" = `python LODESTAR.pyz --no-browser --no-shortcut` from T or proto, driven over
HTTP by `tests/lodestar/lodestar_probe.request` with `Sec-Fetch-Site: same-origin` — the doors a user reaches.

## 0. What reproduced, in one table (RED on T through the real door; GREEN on the prototype)

| item | RED on T (printed) | GREEN on proto (printed) | 3.10 / 3.13 |
| --- | --- | --- | --- |
| E-08-F2 | upload of a windows-1252 / ISO-8859-1 / "UTF-8 over Latin-1 bytes" / undeclared Latin-1 MSPDI: "Read …: 16 tasks", then 45 / 37 / 37 / 37 U+FFFD on the page and in /api/state | the first four refused "The file's bytes are not UTF-8 text…"; ASCII-only declared ISO-8859-1 and BOM + ISO-8859-1 refused "The file declares a text encoding other than UTF-8…"; UTF-8 and lower-case `utf-8` read, names right | both, identical |
| E-11-F1 | Compare page AND workbook headers `Prior Phase (Text2)` over PRIOR values whose file calls Text2 "Stage"; no word | `Prior Stage (Text2)` / `Current Phase (Text2)`; page notice "Fields headed differently" | both, identical |
| E-11-F1 same class | "Use the PRIOR schedule's fields" and the drop's automatic start copy by key: no word that PRIOR heads Text1 / Text2 "Swimlane" / "Stage" where CURRENT says "Area" / "Phase" | the page notice lists both pairs once the fields are chosen (panel words reverted: Q12) | 3.13 |
| E-11-F2 | `Prior Duration` 9.5 d / `Current Duration` 7.6 d for ONE stored 4,560 minutes (PRIOR 480, CURRENT MinutesPerDay 600); no day named on page or workbook | `Prior Duration (d = 8 h)` / `Current Duration (d = 10 h)`, values unchanged | both, identical |
| E-20-F1 (TEETH) | E-20's M2 (the reader calls `date.fromisoformat("20270101")`), archive rebuilt in a copy of T: T's own `test_lodestar_py310.py` "11 passed" — survives | the new `test_a_schedule_is_read_and_exported_alike_on_python_3_10` "FAILED" by name on proto+M2; green on proto ("2 passed" with its twin) | runs both |
| R-110 D1 | a real deck's record with a value nested 1,100 / 3,000 / 5,000 deep: 3.13 RESTORES it, 3.10 "Nothing restored …: the record is not JSON." (false: it is JSON) | both: "…: the record is nested deeper than any LODESTAR record." at every depth past 64 | identical lines |
| R-110 D2 | an item's alt text nested ≥ 1,100 deep: HTTP 500 on 3.10 (record present OR removed), 20,000: 500 on 3.13 | 0 HTTP 500: the item is skipped and counted (read_pptx's own note) | identical |
| D2 same class (NEW) | the studio's JSON door `POST /api/title` with a 3,000-deep body: 3.10 HTTP 500 "LODESTAR hit an unexpected error.", 3.13 400 | 400 "the request body is not JSON" on both | identical |
| R-110 H1 | record row number 10**400: restored, then `GET /export/xlsx/onepager` NO ANSWER in 25 s and `/quit` timed out (the one lock held); 1,048,577 / 0 / `true` taken silently | 1,048,577, 0, `true`, 10**400: "Nothing restored …: the record's list rows are numbered outside a sheet's rows." | both (proto2 on 3.10: identical) |
| R-110 N3 | window control or record window ending 9999-12-31: page, state, PPTX, PDF, XLSX all HTTP 500 | 0 HTTP 500 (control refused by name; record window not taken, as R-96) | both (proto2 on 3.10: identical) |
| N3 same class (NEW) | an EXCEL LIST with a finish 12/31/9999 (Excel's own last date) or 7/15/9999 or a start 0001-01-01; a SCHEDULE task Finish 9999-12-31 / 9999-06-30: every door HTTP 500 until the list is cleared | the row skipped by name / the schedule refused at the door; page 200 | both |

Census (the fix must move no committed value): `read_mspdi` over every committed schedule — the 42 tracked
`.xml`/`.xml.gz` with a `<Project>` root (all declare `UTF-8`, all strict UTF-8, no mark) and MPXJ's conversion of all 29
tracked `.mpp` (declaration `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`): 71 READ on T, 71 READ on proto,
the 71 `repr(Schedule)` digests IDENTICAL (`diff` empty); task years 2012..2029 (no committed schedule nears N3's range).

## 1. E-08-F2 — an MSPDI whose text is not UTF-8 is REFUSED BY NAME (R-89)

**Mechanism (read, then run).** `reports/schedule_read.py::_parse_document` decodes `data.decode("utf-8-sig",
errors="replace")` and hands expat a `str` (expat is then told UTF-8 whatever the file declares). ONE door reaches it:
`lodestar/intake.read` -> `read_mspdi` (grep: the only caller in `src/`); intake sniffs by BYTES, so an 8-bit XML NAMED
`.mpp` is still sniffed XML — ADR-0558's ".mpp-name" class (PR #748's own amendment) does not exist in LODESTAR.

**Fix (the seam: `_parse_document`, one function).**
1. strict decode `data.decode("utf-8-sig")`; `UnicodeDecodeError` -> `ScheduleError(NOT_UTF8_REFUSED)`;
2. `parser.XmlDeclHandler = _refuse_other_encoding`: expat's OWN reading of the declaration (no regex: one traversal, the
   lesson of R-117) — measured to report the declared name even when `Parse()` is given a `str`, identically on 3.10.20
   and 3.13.18 (`r1_expat.py`: ISO-8859-1, `utf-8`, `UTF8`, None, US-ASCII, BOM + ISO-8859-1, `UTF-16` over UTF-8
   bytes); `encoding is not None and encoding.upper() != "UTF-8"` -> `ScheduleError(OTHER_ENCODING_REFUSED)`. Compared
   without case (XML 1.0 §4.3.3; ADR-0558's mutant "case-sensitive" went red on three tracked `utf-8` files).
3. Words (fixed, nothing of the file; default words, the operator's to change): "The file's bytes are not UTF-8 text,
   so its letters cannot be read as written; an MS Project XML file is read as UTF-8 only. Save it as XML again from MS
   Project, which writes UTF-8." / "The file declares a text encoding other than UTF-8; an MS Project XML file is read
   as UTF-8 only. Save it as XML again from MS Project, which writes UTF-8."
4. Docstrings made true (stage F's sentences, owned by the builder): the module docstring's "decoded as UTF-8, … a byte
   that is not UTF-8 replaced, the parser then told the text is UTF-8 whatever the file declares" (:67-70) and
   `_parse_document`'s; "Where this module refuses MORE than the product" gains the two (G14's safe direction; the
   product's twin is #748 / ADR-0558, unmerged — named, not touched).

**Order measured:** strict decode first, so a Latin-1 file that also DECLARES Latin-1 gets the "bytes" sentence; the
"declares" sentence is for valid UTF-8 bytes under a non-UTF-8 declaration (ASCII-only ISO-8859-1; BOM + ISO-8859-1).

**Witnesses (each RED on T; the builder writes them in `tests/reports/test_schedule_read_encoding.py`, NEW, fixtures
built in code from `schedule_page.schedule()` re-encoded — never a file under tests/fixtures):** W1 the four garbling
forms refused by the exact sentence through `read_mspdi`; W2 the same through the real upload door (in-process
`schedule_page.Server` and the page's message), session untouched; W3 lower-case `utf-8`, no declaration, a declaration
naming no encoding, UTF-8 BOM: READ with the names right (no-regression pins — green on T too, the guard against an
over-refusal); W4 the census: every tracked `<Project>` XML reads (42 today) — `test_intake_manifest`-style count.
**Mutants (each red BY NAME):** E8-M1 `errors="replace"` back (W1/W2 red); E8-M2 handler not set (the ASCII ISO-8859-1
and BOM cases red); E8-M3 case-sensitive compare (W3's `utf-8` red); E8-M4 `!= "UTF-8"` replaced by `not
startswith("UTF")` (UTF8 / UTF-16 declared over UTF-8 read: red).
**Files:** `reports/schedule_read.py` (the `_parse_document` hunk + docstrings), the new test module. 3.10: the change
is `bytes.decode` + a pyexpat attribute that exists on 3.10 (measured).

## 2. E-11-F1 — each side headed by ITS OWN file's label; the page says where they differ (R-91)

**Mechanism.** `CompareDoc.extra_fields` is CURRENT's `(key, label)` alone (`reports/onepager_compare.py`, built in
`compare()` from `current.extra_fields`); `extras_headers(fields)` writes `Prior {label}` / `Current {label}` from it —
two call sites: the workbook (`compare_tableset`) and the page's DATA drawer (`web/lodestar_studio.py::_compare_rows`).
The slide's extras run is CURRENT's values under CURRENT's labels (correct, unchanged).
**Same class (hunted):** `web/lodestar_schedule.reuse_mapping` — the automatic start on a Compare drop and the "Use the
PRIOR schedule's fields" panel (`_take_fields`) copy swimlane / include / extras BY KEY; the panel shows THIS file's
labels only. The drop's sentence is counts-only by design (its LAW 1 comment). Also by reading, NOT reproduced: the
Timeline's "keeps the replaced schedule's fields" (a restored record's keys reused on a newly read file) — one page, so
the notice below cannot cover it (question Q6).
**Fix.** (a) `CompareDoc.prior_extra_fields` (LAST field, default `()`; `compare()` passes `prior.extra_fields`);
`extras_headers(fields, prior_fields=())` heads the PRIOR column with the prior's own label for that key (the
current's where the prior does not select it — that column is then empty). (b) `lodestar_schedule.differently_headed(
prior, current)` -> the `(PRIOR heading, CURRENT heading)` of every key BOTH choose (lane, include, extras) whose
headings differ — headings from each document's own file (`chosen_labels`, the extras' from `extra_fields`); a key a
side cannot head (restored, no file) is not compared. (c) A Compare page notice `_headed_notices` (page only, built
like `_restored_notices`, escaped by `caveat`): title "Fields headed differently", text "LODESTAR pairs a field of the
two files by MS Project's field number, not by its name. These fields are headed differently in the two files, so check
that each holds the same thing on both sides; every table heads each side's values with its own file's heading."
items `PRIOR “…” — CURRENT “…”` (default words). (d) `_take_fields`: each field as THIS file heads it, then
` (PRIOR: “…”)` where the other file heads it differently.
**Witnesses (RED on T):** W5 the two-file Compare (Text2 "Stage" / "Phase") through the in-process server: drawer
headers, the workbook's "Compared items" headers, and the notice; W6 after "Use the PRIOR schedule's fields" is PRESSED on a pair whose Text2 is headed "Stage" / "Phase", the notice names
it (red on T: no notice); W7 no notice and
today's headers byte-for-byte where the two files head every field alike (green on T: the no-regression pin).
**Mutants:** F1-M1 `extras_headers` ignores `prior_fields`; F1-M2 `compare()` does not pass `prior.extra_fields`;
F1-M3 `_headed_notices` not added to `page_model`; F1-M4 `differently_headed` compares keys only for extras (lane
renamed: no notice); F1-M5 `differently_headed` skips lane / include (W6 with Text1 renamed: red).
**LAW 1:** the prior's labels already leave in its record (`rec["extras"]`) and stand on its card; the notice is page
only; nothing new leaves. **Files:** `reports/onepager_compare.py`, `web/lodestar_schedule.py`, `web/lodestar_studio.py`.

## 3. E-11-F2 — a duration extra's heading names the day it is counted in (R-91)

**Mechanism.** `schedule_read.display` -> `_show_duration`: `per_day = schedule.declared_minutes_per_day or
schedule.minutes_per_day` (the declared day, else the calendar's); the label carries no day.
**Fix (ONE seam: the label).** `schedule_read._shown_day(schedule)` (the expression, once, used by `_show_duration` too)
and `duration_day(schedule, key)` -> `"d = 8 h"` for every duration kind `display()` shows in `d` (Duration,
Remaining/Actual Duration, Work family, Total/Free Slack, baseline Duration, custom DurationN), `""` otherwise;
`lodestar_schedule.document` heads each extra `"{label} (d = 8 h)"` (`_headed`) in `doc.extra_fields`. So the heading
reaches every table (both pages' drawers and workbooks), the Compare pair (each side its OWN day — F1's per-side
headings carry it), the record (`rec["extras"]`, so a restore keeps it), AND the slide's extras run
(`extras_text`: " · Duration (d = 8 h) 9.5 d") — question Q3 (the alternative: tables only; the slide then names no day).
An elapsed value keeps its own unit `ed` (24-hour days; not changed).
**Witnesses (RED on T):** W8 E-11-v2's case A (MinutesPerDay 600 over the same stored minutes) and case B (a 10-hour
calendar, the option at 8: the heading names 8 h, not the page's "10-hour day") — headings on the page, the workbook,
the deck's slide text; W9 a non-duration extra's heading unchanged (pin).
**Mutants:** F2-M1 `duration_day` returns `""`; F2-M2 it reads `minutes_per_day` (the calendar) instead of `_shown_day`
(case A red); F2-M3 `_headed` applied in `display()`'s value instead of the label (values change: W8's values pin red).
**Files:** `reports/schedule_read.py` (`_shown_day`, `duration_day`), `web/lodestar_schedule.py`.

## 4. E-20-F1 — a SCHEDULE is read on Python 3.10 by a test CI runs

`tests/lodestar/test_lodestar_py310.py` (the only module CI's `lodestar-py310` job runs, three OSes, a skip = a
failure) gains `test_a_schedule_is_read_and_exported_alike_on_python_3_10`: the SHIPPED archive on the 3.10 and on the
test's own interpreter, the same requests — the synthetic `schedule_page.schedule()` (+ one Duration) uploaded, mapped by
the page's form (swimlane, include, Phase, Duration), `/api/state`, the PPTX and the XLSX; then the committed golden
`Large_Test_File2.mspdi.xml.gz` uploaded and read ("is a schedule of 2,125 tasks": 2,125 `<Task>` rows in the member,
counted from its bytes) — every answer a success, every digest equal; and its twin
`test_mutation_a_3_11_behaviour_in_the_reader_fails_the_schedule_run_on_3_10` (E-20's M2 kept: the reader wrapped to
call `date.fromisoformat("20270101")`, built by the real builder — the 3.10 run answers differently). Measured: "2
passed, 11 deselected in 11.79s" on proto; proto+M2 -> the witness FAILED by name; T+M2 -> T's file "11 passed".
Not Java: the `.mpp` door needs Java on three OS runners (out of this item; UNVERIFIED there). **Files:** that test file.

## 5. R-110 D1 / D2 — one JSON, one answer: a nesting bound checked before any parser recurses

**Mechanism.** `json.loads` recurses; Python 3.10 raises `RecursionError` past ~1,000 levels, 3.13 only past ~20,000.
Four sites in the archive parse JSON a drop or a request hands it: `session_payload.parse_payload` (catches it: "not
JSON", a false sentence, and 3.13 restores the same bytes), `pptx_read._record` (catches `ValueError` only: the
`RecursionError` escapes `read_pptx`, whose docstring says it never raises -> HTTP 500; it reads alt text BEFORE it
looks at the record, so the record's presence does not help), `pdf_read._is_payload` (`ValueError` only: same class, by
reading — the PDF door NOT run), `lodestar/server.py::_json_body` (the studio API: 3.10 HTTP 500, measured).
**Fix.** `session_payload.MAX_JSON_DEPTH = 64` and `json_too_deep(text)`: a flat regex scan (`"[^"\\]*(?:\\.[^"\\]*)*"|
[\[\]{}]` — strings skipped whole, brackets counted), no recursion, so the same verdict on every Python. Each site checks
it FIRST: the record -> `PayloadError("the record is nested deeper than any LODESTAR record")`; an alt text -> not a
record (counted by `read_pptx`'s existing note); a PDF attachment -> not the payload; the API -> 400 "the request body
is not JSON". `RecursionError` is also caught at all four (belt and braces). Cost: a 19 MB record-shaped JSON scans in
0.57 s (json.loads 0.25 s); a record is capped at 8 MiB. The writer nests about six deep (a real deck's record).
**Witnesses (RED on T):** W10 (in `test_lodestar_py310.py`, archive on both Pythons) a real export's record with a
1,100-deep value restores with ONE answer on 3.10 and this interpreter (red on T: two answers); W11 a record-less deck
whose item alt text is 3,000 deep: no 500 on either (red on T's 3.10); W12 the API body 3,000 deep: 400 on both; W13
(this interpreter, in-process) the bound's edges: 64 read, 65 refused, a bracket inside a string not counted, an escaped
quote inside a string.
**Mutants:** D-M1 the check removed from `parse_payload` (W10 red on 3.10/3.13 difference); D-M2 removed from
`pptx_read._record` (W11 red: 500); D-M3 removed from `_json_body` (W12 red: 500 on 3.10); D-M4 `MAX_JSON_DEPTH =
5000` (W10 red: between the interpreters); D-M5 strings not skipped (W13 red); D-M6 removed from `pdf_read`
(needs a PDF witness — W14 a PDF whose attachment is 3,000 deep, NOT yet run: the builder runs it red on T first).
**Files:** `reports/session_payload.py`, `reports/pptx_read.py` (imports `json_too_deep` from session_payload — no
cycle: session_payload imports neither reader), `reports/pdf_read.py` (the same), `lodestar/server.py::_json_body`.

## 6. R-110 H1 — a record's row number is a row of a sheet, or the record is refused by name

**Mechanism.** `_check_rows` asks only `isinstance(row[0], int)` (so `true` passes); `_rows_table` builds
`range(2, last + 1)` rows. The workbook door is already bounded (`xlsx_read._row_number`: past 1,048,576 refused); the
JSON doors (PPTX, PDF) were not. **Fix.** `xlsx_read.LAST_ROW = 1_048_576` (public; `_MAX_ROWS = LAST_ROW`, one
source) and `_check_rows`: `isinstance(row[0], bool) or not 1 <= row[0] <= LAST_ROW` -> `PayloadError("the record's
{what} rows are numbered outside a sheet's rows")` — lists and the risk register alike, on every carrier.
**Residual (measured, NOT the ruled item):** a REAL workbook with a stray cell at Excel's row 1,048,576 uploads, and its
workbook export then takes 10.8 s and writes 13,685,340 bytes (the dense restore sheet) — bounded, not a hang (Q7).
**Witnesses (RED on T):** W15 a real deck's record with row 2 renumbered 10**400: refused, session untouched (on T it
is restored and the export never answers — the test bounds it with a timeout); W16 1,048,577, 0 and `true` refused;
1,048,576 restored (the edge). **Mutants:** H-M1 the bound removed (W15 hangs: the timeout fails it by name); H-M2 bool
allowed (W16 `true`); H-M3 `<` for `<=` at the top (1,048,576 refused: W16's edge red). **Files:**
`reports/session_payload.py`, `reports/xlsx_read.py`.

## 7. R-110 N3 — a date no slide can draw is refused where it ENTERS, at every door

**Mechanism.** `reports/onepager.py::plot_window` (two callers: `build_layout`, `build_compare_layout`): `window[1] + 1
day`, `hi ± 183 days`, `lo - 183 days`, `_next_month(hi)` -> year 10000. Measured edges: window end 9998-12-31 draws
(0.44 s); 9999-12-01 and 9999-12-31 raise; a list date 7/15/9999 raises (hi + 183 days); 0001-01-01 raises.
**The class is wider than the ruled item:** the same 500 comes from an Excel list's own cell (12/31/9999 is Excel's last
date — a plausible "open end"), from a schedule task's date, and from a record's window. The data date alone does not
reach it (it is drawn only within six months of the data).
**Fix.** `reports/onepager.py`: `FIRST_DRAWN = 0002-01-01`, `LAST_DRAWN = 9998-12-31`, `can_draw(*days)` and the
words `OUTSIDE_DRAWN` ("a slide draws dates from 0002-01-01 to 9998-12-31 only", default words). `can_draw` is checked where a
READ date BECOMES something drawn — never inside `parse_date` (QC-3, a premise of my first prototype that FELL: `parse_date`
also tells a header row from a data row, `onepager_risks.py:233`, so bounding it there would change header detection
for a row holding a far date). Doors: the list's row reader (after `start, finish = span`, both layouts: "row 3 (A ·
Far): a date — a slide draws …; skipped"), the risk register's row (`onepager_risks.py:343`), `parse_window` (its
own sentence), `session_payload` (a schedule record's rows refused by name; its WINDOW not taken — R-96's rule for an unreadable
window, whose "say so" is already backlog), and `lodestar/intake.read` (a schedule with a task dated outside: refused by
name at the door — MS Project writes no date past 2149; committed tasks span 2012..2029). The DATA DATE needs no bound: I read
`hi = max(hi, today)` (within ~6 months of the data) as a door and MEASURED it false (`r3c_today.py`: a list ending
9998-12-01 plus a data date 9999-12-31 draws 200 on T) — with the data bounded, the data date can only widen to a
drawable span. My first proto bounded it anyway; proto2 does not (smallest fix). The name `can_draw` (not `drawn`):
`session_payload` already has locals called `drawn` (shadowing, caught on review).
**Witnesses (RED on T):** W17 the window control 2027-01-01 -> 9999-12-31 (page 500 on T); W18 the record window (a
real export, window edited) — the page after the restore (500 on T); W19 an Excel list with 12/31/9999 (500 on T);
W20 a schedule with Finish 9999-12-31 (500 on T); W21 the edges: 9998-12-31 and 0002-01-01 draw (200), 9999-01-01 and
0001-12-31 refused. **Mutants:** N-M1 the list row's check removed (W19 red); N-M1b `parse_window`'s check removed (W17); N-M6 the risk row's check
removed (a risk dated 12/31/9999: 500); N-M2 `_window`'s check removed (W18);
N-M3 intake's check removed (W20); N-M4 `LAST_DRAWN = 9999-12-31` (W21); N-M5 the record rows' check removed (a
schedule record with 9999: 500).
**Files:** `reports/onepager.py` and `reports/onepager_risks.py` (SHARED with POLARIS²'s One-Pager: a product change
riding in #738 — Q8), `web/onepager_actions.py` (`parse_window`), `reports/session_payload.py`, `lodestar/intake.py`.
**For lane DD:** DD-b's new default (the data date = the file's StatusDate) needs no bound either (the measurement
above); nothing for DD to change.

## 8. Pins that move (measured on the prototype) and what is still owed

Run: 93 of the 206 non-browser test files that name a changed thing (41 on `proto` before the N3 rework, 52 of the
changed modules' own files on `proto2`, 10 re-run on the final `proto2`; one file per pytest, summaries in
`$B/scratch/R-D/pins_proto_part1.log`, `pins_proto2.log`, `batch5.log`): 3,507+ passed; the reds, each judged:

| test (by name) | why it moves | move (each a lead note: anti-weakening) |
| --- | --- | --- |
| `tests/reports/test_schedule_read.py::test_a_bad_value_where_the_product_passes_over_it_refuses_nothing[a declared encoding, which the product does not read]` and `[a byte that is not UTF-8, which the product replaces]` | R-89 overrules G14 for exactly these two | the two cases leave `_G14_READ_BY_BOTH` and become REFUSALS asserted by the exact sentence |
| `…::test_bytes_that_are_not_a_schedule_are_refused_by_name[<?xml … encoding="no-such-code"…]` and `[… encoding="utf-7" …]` | were refused "no usable project start" (their own docstring: a pin moved by name under G14) | now refused by `OTHER_ENCODING_REFUSED` (refused earlier, by the true reason) |
| `…::test_a_declared_encoding_is_not_read_and_a_byte_that_is_not_utf_8_is_replaced` | pins the very garbling (`Caf� fa�ade`) E-08-F2 is | renamed `…_is_refused_by_name`; the product's twin stays as the stated contrast |
| `tests/lodestar/test_lodestar_intake.py::test_utf_16_with_no_mark_is_refused_by_name_never_read[le]` / `[be]` | its premise line "the reader READS it and garbles" (:326-329) — the reader now refuses it | `pytest.raises(ScheduleError, match=…not UTF-8 text…)`; the test's claim (the sniff refuses first, the reader never called) unchanged |
| `tests/lodestar/test_lodestar_schedule.py::test_a_duration_extra_is_shown_by_display_g35s_named_exception` | `doc.extra_fields == (("std:Duration", "Duration"), …)` | `"Duration (d = 8 h)"`; the values (`1.88 d`) do not move |
| `tests/lodestar/test_lodestar_schedule_card.py::test_a_schedule_that_waits_beside_a_mapped_one_takes_its_fields_in_one_press[prior]/[current]` | red ONLY under my first panel words (P2V-2's ruled pin) | NOT moved: the panel change reverted (Q12); 24 passed on proto2 |

Environment-only, not pins: `tests/installer/test_installers.py` (embedded-wheel lockstep: any src change; the lead's
rebuild), `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_013…` (red in a COPY with no `.git`: "git ls-files …
exit status 128"; on T "1 passed, 16 xfailed"). `tests/lodestar/test_lodestar_pyz.py`: 36 passed on proto2 because its
archive was rebuilt there — the builder sees the lockstep red until the lead rebuilds.
Green on proto2, among others: `test_onepager_deck_exports.py` (30, the F3 digests — no duration extra in its cases),
`test_onepager_deck.py` (48), `test_session_payload*.py`, `test_onepager_window*.py`, `test_onepager_risks.py`,
`test_lodestar_restore_api.py`, `test_lodestar_studio_api.py`, `test_lodestar_py310.py` (13, with the two new).

OWED (UNVERIFIED here, the builder's): the other 113 non-browser files and the 15 browser files naming a changed thing
(the slide's extras run grows by " (d = 8 h)" where a duration extra is drawn: any browser/layout pin on such a deck);
the PDF door of D1 (W14); D1/D2 on 3.11 / 3.12; Windows and macOS.

## 9. Files owned, overlaps, and the order of sub-stages

| sub-stage | items | files (src) | overlap |
| --- | --- | --- | --- |
| R1 reader | E-08-F2, E-20-F1 | `reports/schedule_read.py` (`_parse_document` + docstrings); tests: new encoding module, `test_lodestar_py310.py` | none with P; DD reads `status_date` from the reader but edits no reader code |
| R2 record | D1, D2, H1 | `reports/session_payload.py` (`MAX_JSON_DEPTH`, `json_too_deep`, `parse_payload`, `_check_rows`), `reports/pptx_read.py`, `reports/pdf_read.py`, `reports/xlsx_read.py`, `lodestar/server.py::_json_body` | DD-a edits OTHER functions of session_payload; P edits `server.py` STATIC_ASSETS and DD-b `_dates/_studio/_preview/_get`: different functions — a three-way merge (R-92's precedent) |
| R3 headings | E-11-F1, F2 | `reports/onepager_compare.py`, `reports/schedule_read.py` (`_shown_day`, `duration_day`), `web/lodestar_schedule.py` (`document`, new helpers), `web/lodestar_studio.py` (`_compare_rows` header, `_headed_notices`, `page_model`) | DD-a edits `lodestar_schedule.document`; DD-b and P edit `lodestar_studio.py` — SERIALIZE after DD |
| R4 dates | N3 | `reports/onepager.py` (constants, `can_draw`, the list row), `reports/onepager_risks.py`, `web/onepager_actions.py` (`parse_window`), `reports/session_payload.py` (the schedule record's rows, `_window`), `lodestar/intake.py` | DD-a edits `schedule_from_record`'s neighbours and `restore_payload` in session_payload, DD-b `onepager_actions`: same FILES, other functions — serialize after DD to keep merges trivial |

Default order: R1 and R2 now (one worktree, one builder), R3 and R4 after DD is carried in (one builder), each with its
two verify loops (Opus: Fable spent). The archive is rebuilt by the lead at each carry-in.

## 10. RULINGS THE LEAD MUST MAKE (yes / no; my default in brackets; the measured reason beside it)

- Q1 [yes] Refuse a declared US-ASCII or ISO-8859-1 over all-ASCII bytes too (R-89's words "a declared encoding that
  is not UTF-8"). ADR-0558 (#748, unmerged, POLARIS paused) READS them; such a file reads correctly today. No committed
  file declares either (42 of 42 "UTF-8").
- Q2 [yes] Refuse `UTF8` (no hyphen) — not an IANA name; expat reads it through Python's codec; nothing writes it.
- Q3 [yes] The day goes into the extra's LABEL, so the slide's extras run carries it too (" · Duration (d = 8 h) 9.5 d")
  and the record keeps it; [no] would put it in the table headings only (the slide then names no day).
- Q4 [yes] The drop's automatic "starts from the PRIOR schedule's fields" sentence stays counts-only (its LAW 1 comment);
  the page notice carries the headings.
- Q5 [yes] Default words as written in §1-§3, §7 (the operator's to change at close-out).
- Q6 [no — backlog] The Timeline's "keeps the replaced schedule's fields" onto a newly read file (by reading; not
  reproduced) gets no words in this lane.
- Q7 [backlog] H1's residual: a real list with a stray cell at row 1,048,576 exports in ~11 s / 13.7 MB (bounded).
- Q8 [yes] N3 is fixed for the CLASS (list cells, the window control, the record, the schedule door), not only the
  window; `reports/onepager.py::parse_date` is shared with POLARIS²'s One-Pager pages — a product behaviour change
  riding in #738, named in the ADR (as R-92 named lane X's). [no] would fix the two window doors only and leave the
  list / schedule 500s to the backlog.
- Q9 [yes] The range is 0002-01-01 .. 9998-12-31 (the narrowest that removes every measured 500), not MS Project's
  1984..2149 nor Excel's 1900..9999.
- Q10 [no] A bound on the data date (typed, restored, or DD's StatusDate default): measured unnecessary (§7).
- Q11 [yes] Order: R1 + R2 now, R3 + R4 after DD's carry-in (§9).
- Q12 [no] Put the other file's heading beside each field on the "Use the … schedule's fields" panel (prototyped,
  then reverted: it breaks the ruled pin P2V-2 by name). [yes] would move that pin's second assert BY NAME.
