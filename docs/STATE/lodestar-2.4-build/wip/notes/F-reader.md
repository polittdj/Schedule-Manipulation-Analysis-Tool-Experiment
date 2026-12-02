# Stage F-reader — the reader's and the slack replica's confirmed findings (notes, kept current AS I GO)

Started 2026-12-02 02:49Z by the FIRST F-reader agent (no F-reader.md existed). Model: Opus 5.5.
Tree at start: branch claude/nice-fermi-vwsjau, HEAD 95d39c5a. `git status --short` at start:
 M docs/STATE/lodestar-2.4-build/CONTRACT.md, M .../wip/notes/D1-V.md, ?? .../wip/attack-A/, ?? .../wip/notes/F.md
(none of them mine). A stage "F" agent started 02:30Z and left only a stub F.md (status board, nothing reproduced).
Scratch for this stage: <scratchpad>/build/F-reader/

OWN: src/schedule_forensics/reports/schedule_read.py, src/schedule_forensics/reports/schedule_slack.py,
     tests/reports/test_schedule_read.py, tests/reports/test_schedule_slack.py. NOT the archive, NOT the bridge.

## STATUS BOARD (update after every step)

| item | reproduced? | red test | fix | green |
|---|---|---|---|---|
| 1 V-04 lag formats | | | | |
| 2 V-05/G18 half-up | | | | |
| 3 V-06 ed / cost tie | | | | |
| 4 V-08 calendars deviation | | | | |
| 5 G14 refuse what mspdi refuses | | | | |
| statics / tests / py3.10 / parity | | | | |

IN PROGRESS: reading. DONE reading: CONTRACT, STAGE-RULES, V.md, A1 closer probe + fuzz scripts/logs,
schedule_read.py (all), schedule_slack.py (all), importers/mspdi.py (all 1355), importers/_common.py (all),
model/{_base,task,assignment,resource,relationship,schedule,calendar}.py, units.py minutes_to_days.
EXACT NEXT STEP: read the two test files; then write the G14 refusal inventory below into code.

## G14 — the product's refusal points (read from importers/mspdi.py + _common.py + model/*, 02:55-03:10Z)
"The product" for BYTES = parse_mspdi_text(data.decode("utf-8-sig", errors="replace")) — read in
web/app.py:8046 (_parse_upload) and importers/mpp_mpxj.py:478 and mspdi.py:135. ANY exception = not read
(ImporterError, and crashes: decimal.InvalidOperation / Overflow, OverflowError).
Measured (F-reader/enc_probe.py): product READS UTF-16 without a BOM (expat auto-detects even under the
forced utf-8; with a DTD it EXPANDS the entity), REFUSES UTF-16 WITH a BOM (lossy decode -> U+FFFD U+FFFD
-> 'invalid token' col 0). Reader before this stage: reads all four UTF-16 variants -> G14 gap.
Missing in the reader (each needs a hand-built red):
 X1 substring test '<!DOCTYPE' / '<!ENTITY' anywhere in the decoded text (comment / CDATA / PI);
 X2 the product's decode pipeline (utf-8-sig/replace, then expat forced to UTF-8 like ET's str feed):
    UTF-16/32 with a BOM refused; invalid UTF-8 read with U+FFFD; a declared encoding ignored.
 P1 MinutesPerWeek, DaysPerMonth not a whole number (_int).
 T1 task RemainingDuration / Work / ActualWork: iso span (regex + quantize overflow).
 T2 task TotalSlack (_int; round(raw/10) OverflowError), ConstraintType, DurationFormat, Type,
    LevelingDelay (_int).
 T3 task PhysicalPercentComplete, Cost, ActualCost (parse_float: Decimal(text)).
 T4 the PRIMARY baseline (first <Baseline> whose Number text == "0", else the first): Cost (float),
    Duration, Work (span).
 N1 blank rows (IsNull==1) via _project_baseline_finish: if not Summary: UID _int; UID==0 skip;
    inactive skip; else the primary baseline as T4.
 R1 Resources/Resource: UID _int; skip when UID or Name absent; Type _int; AvailabilityPeriod rows:
    AvailableUnits float, negative -> ValidationError; MaxUnits (only with no rows) float, negative;
    Rates/Rate (RateTable "0"/absent) StandardRate/OvertimeRate float; no rows -> scalar float;
    the value IN EFFECT at (status or anchored start) negative -> refuse; CalendarUID _int;
    duplicate UID among kept resources -> Schedule validator.
 A1 Assignments/Assignment: TaskUID, ResourceUID _int; skip None/neg; Work, RemainingWork span; Units
    float; LevelingDelay _int + round(x/10) OverflowError when nonzero; TimephasedData Type 1/2 with
    both dates parsed -> Value span; Type 5 with both dates and finish>start -> Value float; any block
    1/2/3 -> every Type-2 Value exact span (+ sum*60 quantize), then Type-3 likewise; Baseline (Number
    text or "0" == "0") Cost float; ActualCost float.
 Never refuses in the product: calendars (except the anchored start), links beyond what the reader does,
 Task/Assignment/Relationship model validators (all inputs clamped).

## Log
- 03:12Z read both test files whole (test_schedule_read.py 2313 lines, test_schedule_slack.py 1231 lines).
- 03:13Z start hashes in F-reader/start.sha256 (the 4 owned files == HEAD 95d39c5a).
- 03:14Z BASELINE `python -u -m pytest tests/reports/test_schedule_read.py tests/reports/test_schedule_slack.py -q -p no:cacheprovider -x` -> 240 passed in 30.85s, EXIT 0.

## FINDING for the lead (QC-2, scoped) — G18's "the product's own rule" holds for driving slack, NOT for durations / costs
- engine/driving_slack.py -> model/units.py::minutes_to_days (Decimal ROUND_HALF_UP): 60/480 = 0.13. The replica matches.
- web/state.py:1768 `_days` (activity rows: remaining / baseline / work days) = float `round(minutes / per_day, 2)`;
  web/state.py duration_days = `round(..., 1)` (ONE decimal); engine/grouping.py:72 `_days` = f"{round(m/per_day, 2):g}";
  engine/grouping.py:85 `_cost` = f"{round(value, 2):g}". Python float round at an exact binary tie is half-even:
  measured `round(60/480,2)=0.12`, `round(300/480,2)=0.62`, `round(0.125,2)=0.12`.
  So for a DURATION the product shows 1 h on an 8-hour day as 0.12 (state.py) where G18 pins 0.13; a cost tie
  0.125 shows 0.12 in grouping where the reader shows 0.13 (and the formats differ: '1334' vs '1,334.00').
  I pin what the brief says (half-up) and leave the re-ruling to the lead.

## Step 1 DONE 03:40Z — V-04 (lag formats), V-05 slack half, V-08 pin (tests only; the modules were already right)
MPXJ 16.2.0 oracle for the codes (javap of org.mpxj.mspdi.DatatypeConverter.parseDurationTimeUnits, F-reader/mpxj/dc.txt):
3/35 MINUTES, 4/36 ELAPSED_MINUTES, 5/37 HOURS, 6/38 ELAPSED_HOURS, 7/39/53 DAYS, 8/40 ELAPSED_DAYS, 9/41 WEEKS,
10/42 ELAPSED_WEEKS, 11/43 MONTHS, 12/44 ELAPSED_MONTHS, 19/51 PERCENT, 20/52 ELAPSED_PERCENT, every other code
(13-18, 21-34, 45-50, default) -> the project's default duration units. NOTE for the lead: MPXJ reads 53 as DAYS;
the reader keeps refusing a non-zero lag in 53 (pinned as "estimated null"), the safe direction.
Tests added (tests/reports/test_schedule_slack.py):
 - test_a_lag_this_program_cannot_convert_refuses_the_trace_that_crosses_it: pin MOVED by name from 4 codes
   (19, 20, 8, 99) to 28, each its own case (elapsed 4 6 8 10 12 36 38 40 42 44; percent 19 20 51 52; null 21 53;
   unknown 0 1 2 13 18 22 34 45 50 54 99 -1): non-zero on the trace -> kind 'lag'; off the trace -> 480;
   zero -> answered == engine. Reason: V-04 (R05g survived the 4-code pin).
 - NEW test_a_lag_in_a_working_format_is_subtracted_as_the_engine_subtracts_it[10 working codes + no LagFormat]
   -> 455 == engine.
 - NEW test_an_hour_of_an_eight_hour_day_is_0_13_days_half_up_as_minutes_to_days_rounds_it (G18; oracle
   model.units.minutes_to_days): days 0.13 / 0.63 / -0.13, format_days '0.13 d' etc.
 - NEW test_the_reader_builds_the_project_calendar_and_the_calendars_tasks_name_and_no_other (V-08): product
   registry [1,2,4], reader [1,2]; slack == engine for targets 2, 5, 1 (0, not the 480 the crew calendar gives).
GREEN: `pytest tests/reports/test_schedule_slack.py -k "lag_this_program or working_format or eight_hour_day or
 builds_the_project_calendar"` -> 41 passed in 0.63s.
RED (F-reader/mutate.py, fresh scratch copy of src, tests from the repo):
 - R05g killed by ...test_a_lag_this_program_cannot_convert_refuses_the_trace_that_crosses_it[elapsed minutes];
   without -x (F-reader/count_fail.py) EXACTLY the 10 cases R05g adds fail: elapsed minutes/hours/weeks/months,
   estimated elapsed minutes/hours/days/weeks/months, estimated elapsed percent (10 failed, 18 passed).
 - R05d killed by ...[estimated elapsed days].
 - FS1 (format_days half-even, mine) and S21 (days half-even, V's) killed by test_an_hour_of_an_eight_hour_day...
   (and, in the full run, first by the pre-existing test_days_are_the_products_minutes_to_days...).
 - FR1 (build every calendar, mine) killed by test_the_reader_builds_the_project_calendar... (full run: first
   by the pre-existing differential test_a_written_document_reads_as_the_product_reads_it).
Results: F-reader/mut/results-v04-v05-v08*.tsv.
EXACT NEXT STEP: V-05 display half + V-06 tests in test_schedule_read.py; then G14.

## Step 2 (tests written, RED observed) 04:05Z — V-05 display, V-06, G14 (test_schedule_read.py)
V-05/V-06 tests (green on the current module, red under the mutants):
 - NEW test_a_day_figure_at_a_tie_is_shown_half_up_as_minutes_to_days_rounds_it (PT1H -> '0.13 d', TotalSlack 600
   -> '0.13 d', FreeSlack -3000 -> '-0.63 d', custom PT5H -> '0.63 d', custom -PT1H -> '-0.13 d'; oracle
   model.units.minutes_to_days).  D07 killed by it (F-reader/mut/results-v05-v06.tsv).
 - NEW test_a_duration_is_shown_in_elapsed_days_exactly_in_the_products_elapsed_formats[29 codes] (oracle: the
   product's _ELAPSED_DURATION_FORMATS + Task.duration_is_elapsed; task, baseline 0 and custom duration each by
   its own format).  D15 killed by [36].
 - NEW test_a_cost_at_a_tie_of_the_hundredth_is_shown_half_up (12.5 -> '0.13', 1234412.5 -> '12,344.13',
   -12.5 -> '-0.13').  D14: killed — see the targeted run below (the full run stopped at [-1] first).
 - D16: EQUIVALENT. unit == "work" only for std:Work / std:Actual Work / std:Remaining Work; duration_formats
   never holds those keys (task format -> std:Duration/Remaining Duration/Actual Duration; baselines ->
   bl:N:Duration; custom -> ext:*), so .get(key) is None with or without the guard. No input tells them apart.
BUG FOUND by the new elapsed test (QC-1 red): case [-1] FAILS on the current module: a stored DurationFormat
 "-1" collides with the reader's sentinel _UNREADABLE_FORMAT = -1 -> all three durations shown as stored
 'PT36H0M0S' where the product reads -1 as a non-elapsed code ('4.5 d'). Fix planned: duration_formats holds the
 stored TEXT of each code (no sentinel); display parses it.
G14 tests: test_every_file_the_product_refuses_is_refused_here_by_name[52 cases] + twins
 test_a_bad_value_where_the_product_passes_over_it_refuses_nothing[21 cases] + 5 moved pins.
RED on the current module (F-reader/g14-red.txt): 63 failed, 60 passed:
 - 52/52 refused cases fail: 48 "DID NOT RAISE ScheduleError" (the reader READ the file; in each the product
   raised the class the case names — the oracle held), 4 UTF-16/32-with-a-mark refused but with expat's
   'encoding specified in XML declaration is incorrect' instead of the byte-order-mark sentence;
 - twins: 'a declared encoding' and 'a byte that is not UTF-8' (reader refused; product reads); other 19 green;
 - moved pins red: declaration keyword in CDATA / comment (2), declared-encoding-not-read (1), bytes rows (3),
   UTF-16 with a mark plain document (2); elapsed [-1] (the bug).
EXACT NEXT STEP: implement in schedule_read.py: product decoding + keyword test + BOM sentence; G14 checks
 (project ints, task fields, primary baseline, blank rows, resources, assignments); duration_formats as text;
 docstring (G14 list, extra-refusal kinds, V-08 deviation). Then green.

## Step 3 DONE 04:25Z — module implemented, GREEN
schedule_read.py: product decoding (utf-8-sig/replace -> expat Parse(str), forced UTF-8) + the product's keyword
test + a byte-order-mark sentence; G14 checks: MinutesPerWeek/DaysPerMonth; task whole numbers (ConstraintType,
DurationFormat, Type, LevelingDelay, TotalSlack + its /10 overflow), spans (RemainingDuration, Work, ActualWork),
numbers (PhysicalPercentComplete, Cost, ActualCost), the primary baseline (Cost/Duration/Work); blank rows
(_project_baseline_finish rule); resources (UID, Type, AvailableUnits, MaxUnits, rate tables A, CalendarUID,
below-zero, duplicates); assignments (TaskUID, ResourceUID, Work, RemainingWork, Units, LevelingDelay + overflow,
time-phased 1/2/5 values, the record sums of 2 and 3, baseline cost, actual cost). duration_formats now holds the
stored TEXT (the -1 sentinel bug). _exact_span split out of _span_minutes (R09's anchor line kept verbatim).
Docstring: G14 list, the extra-refusal kinds (G14's three + three more), V-08 deviation, the XML guard.
GREEN: `python -u -m pytest tests/reports/test_schedule_read.py tests/reports/test_schedule_slack.py -q -p
 no:cacheprovider` -> 383 passed in 34.24s, EXIT 0 (240 before + 143 new cases).
ruff check (4 files) clean; ruff format applied to my 3 edited files (3 files left unchanged on the re-run).
py3.10 XML probe (F-reader/py310/xml_probe.py, -I -S): 3.10.20 == 3.13.18 line for line; UTF-16 no mark read,
with a mark refused by the BOM sentence, DTD in UTF-16 no mark refused by the hook, declared no-such-code/utf-7
read, cp1252 / latin-1 bytes read with U+FFFD; no third-party module.
EXACT NEXT STEP: teeth — one mutant per new refusal (removed -> its case red by name) and over-wide mutants for
the twins; then the corpora proof (seeded + hostile + a resources/assignments corpus).

## Step 4 DONE 04:40Z — teeth: 40/40 G14 mutants killed BY NAME (F-reader/mut/results-g14.tsv)
FG01-FG25 (each new refusal removed / the sentinel bug put back) each killed by its own case of
test_every_file_the_product_refuses_is_refused_here_by_name[...] (or the moved pins: FG01 by
...declaration_keyword_anywhere...[in a CDATA section], FG03 by the twin [a declared encoding...], FG24 by
test_a_value_that_is_not_what_its_kind_expects_is_shown_as_stored, FG25 by ...elapsed_formats[-1]).
FW01-FW15 (each refusal written too wide) each killed by its own twin of
test_a_bad_value_where_the_product_passes_over_it_refuses_nothing[...]. 1-2 s each.
EXACT NEXT STEP: corpora proof F-reader/subset.py (seeded 40,000 = fuzz_diff.document; hostile 60,000 =
hostile.py seed 2; plus a hostile corpus over the G14 documents, which the old sources never reach).

## Step 5 (05:05Z) — corpora proof, a refuted rule, the fix
Harness F-reader/subset.py: the product ON THE BYTES (decode utf-8-sig/replace -> parse_mspdi_text; ANY exception =
not read), the reader; violations, extra refusals classified by G14 kind (kind 2 re-checked with the product's own
lag functions), values compared where both read (trd._disagreements), the hostile surface walk.
RED CONTROL (stage A's reader, HEAD's schedule_read.py, PYTHONPATH=F-reader/old-src):
  hostile 2 x 60,000: 9 VIOLATIONS (product refuses, reader reads) + 1 extra refusal of no named kind ('text
  encoding') + 38 kind-2 + 282 kind-3 — exactly stage A's hostile log. (subset-OLD-hostile-2-60000.log)
  hostile-g14 3 x 30,000: 11,822 VIOLATIONS, 268 extra of no named kind. (subset-OLD-hostile-g14-3-30000.log)
NEW reader:
  seeded 1..40,000: 39,170 both read, 830 both refuse, 0 violations, 0 extra; 5,945,010 values, 0 differ. 79.1 s
  hostile 2 x 60,000: 34,624 both read, 25,056 both refuse, 0 violations; extra = 38 kind-2 + 282 kind-3 (all
    named), 0 other; 3,143,856 values compared, 0 differ; 15 'both refuse, product BREAKS' (2 InvalidOperation,
    13 Overflow); surface 0 faults. 69.3 s
  hostile-g14 3 x 30,000 (FIRST run): 0 violations but 19 extra refusals of NO named kind. REFUTED: my superset
    rule took every text this reader cannot parse as "a date the product may read"; all 19 were junk dates
    ('abc', '1', 'Infinity', 'P1D', '-4800', ...) beside a bad rate / block value (F-reader/why19.py).
  FIX: _may_be_a_date_to_the_product — a NECESSARY condition: the text begins with a 4-digit year >= 1985 then
    -MM-DD / MMDD (a real calendar day) / -Www / Www. First version also parsed the time: REFUTED by
    F-reader/shape/shape_fuzz.py (627 texts fromisoformat 3.11-3.13 reads that it rejected, e.g. '08:00:000Z',
    '08:00:00/Z', '08:100+05'). Prefix-only version: 0 counterexamples on 3.11.18, 3.12.3, 3.13.18 over
    3 x (200,026 + 200,026 + 300,026) texts (loose ~25%, as intended).
  hostile-g14 again: 0 violations, extra 2 kind-2 + 1 of no G14 kind: RatesFrom '2026-03-02T24:00:00' (date-
    shaped; 3.11-3.13 read no 24th hour, the product starts the row at no date and reads the file; the reader
    cannot tell which row is in force -> refuses). Named in the docstring as the sixth extra kind; pinned by
    test_a_value_whose_reading_turns_on_a_date_this_reader_cannot_read_is_refused.
New tests: refused cases [a block dated in a form only the product's parser reads], [a rate below zero in force
from a date only the product's parser reads]; twins [a block whose start is no date at all], [a rate below zero
from no date at all, and no longer in force]; test_a_text_the_products_parser_reads_as_a_date_always_begins_as_one;
the kind-6 pin. FP1-FP6 mutants all killed by name (results-predicate.tsv).
EXACT NEXT STEP: full two files once; re-run the three corpora on the FINAL code; statics; py3.10; parity; V's
whole mutant list as a regression check.
