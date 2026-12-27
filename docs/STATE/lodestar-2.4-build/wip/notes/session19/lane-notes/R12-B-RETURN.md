# R12-B RETURN — lane R, R1 + R2 BUILDER (session 19, lead A185; Opus 5.5, effort high)

STATUS: DONE (with NOTES; no lead ruling needed). Tree T = `$B/wt/R12` (f197e16 + my edits, uncommitted, unpushed).
Notes (every printed line, every command): `$B/notes/R12-B.md`. Probes: `$B/scratch/R12-B/probes/`, outputs `.../out/`.
LODESTAR.pyz NOT rebuilt in T: REBUILD NEEDED at carry-in (built and tested in the copy `$B/scratch/R12-B/tbuild`).

## Files changed (git -C T status: 10 M, 2 new)
src: `reports/schedule_read.py` (NOT_UTF8_REFUSED, OTHER_ENCODING_REFUSED, _refuse_other_encoding, _parse_document strict decode
+ XmlDeclHandler, docstrings made true) · `reports/session_payload.py` (MAX_JSON_DEPTH 64, _JSON_TOKEN = v2 regex, TOO_DEEP,
json_too_deep, parse_payload, _check_rows row / width / grid, xlsx_read import) · `reports/xlsx_read.py` (LAST_ROW, LAST_COLUMN,
MAX_PADDED_CELLS public, the private names = them) · `reports/pptx_read.py` (_record) · `reports/pdf_read.py` (_is_payload) ·
`lodestar/server.py` (_json_body). = the prototype's R1 + R2 hunks only (no R3 _shown_day / duration_day, no R4).
tests: NEW `tests/lodestar/test_lodestar_schedule_encoding.py` (W1-W4) · NEW `tests/reports/test_session_payload_bounds.py`
(W13, W15a, W16, W16b) · `tests/lodestar/test_lodestar_restore_api.py` (+W15) · `tests/lodestar/test_lodestar_py310.py`
(E-20 witness + twin from the prototype; + W10, W11 x2, W12, W14 x2, W15a doors on 3.10 AND here; docstring made true) ·
pins moved BY NAME in `tests/reports/test_schedule_read.py` (5) and `tests/lodestar/test_lodestar_intake.py` (2).

## QC-3 premises (pristine copy of f197e16, archive as a program, 3.13 AND 3.10) — all 18 SURVIVED
E-08 four garbling forms "Read Schedule.xml: 16 tasks." fffd=32 (both); ASCII declared US-ASCII / ISO-8859-1 read right (Q1's cost);
E-20 M2 survives T's py310 file "11 passed"; D1 record 1,100 deep 3.13 restored / 3.10 "not JSON"; D2 alt text 3,000, /api/title
3,000, PDF 1,100 + 3,000 -> HTTP 500 on 3.10 only; H1 10**400 / 1,048,577 / 0 / True restored, then xlsx export "TimeoutError in
25.0s"; A-3 width 16,385 and 20 x 1,048,576 PARSED; A-1 v1 regex 32,001 ch 5.489 s vs v2 0.002 s; v2 = independent oracle on 3,000
documents ("differ on 0"); real records nest 7 deep (31 states + risks), rows 1..401; one door to read_mspdi; expat decl handler
3.10 = 3.13; no import cycle; the two carriers outside parse_payload number rows themselves; census 71 READ.

## Witnesses red -> green
- W1 (12 cases) + W2: RED on a pristine copy "13 failed, 10 passed"; GREEN on T "23 passed". W3 (9) + W4 green on both (guards).
- W13 x4, W15a x3, W16 x6 + edges, W16b x4: pristine "18 failed, 4 passed" (4 = the inside-budget edges); T "22 passed".
- W15 x4 (+ edge): pristine "4 failed, 1 passed"; T restore_api "20 passed".
- W10, W11 x2, W12, W14 x2: on f197e16's archive "6 failed, 4 passed"; on the rebuilt archive (tbuild) py310 file "23 passed".
- E-20 witness: on the M2 archive + new file "FAILED ...::test_a_schedule_is_read_and_exported_alike_on_python_3_10" (3.10 drop 500).
- Through the doors, rebuilt archive, 3.13 = 3.10: the four forms "The file's bytes are not UTF-8 text…", the five declared
  "…declares a text encoding other than UTF-8…", UTF-8 forms read with names right; records "nested deeper than any LODESTAR
  record", alt text 3 / 4 items, call 400, PDF "carries no slide record", H1 x4 "numbered outside a sheet's rows"; 0 HTTP 500.

## Mutants (copies of T; D-* with the archive rebuilt in the copy), each RED BY NAME
E8-M1 5 (W1 garbling x4 + W2) · E8-M2 9 (W1 declared x8 + W2) · E8-M3 2 (W3 utf-8, Utf-8) · E8-M4 4 (W1 UTF8, utf8, UTF-16 + W2) ·
D-M1 3 (W10, W13 x2) · D-M2 1 (W11 removed) · D-M3 1 (W12) · D-M4 9 · D-M5 2 (W13 x2) · D-M6 2 (W14 x2) · D-M7 = A1 1 (W15a
unterminated, 214 s) · H-M1 11 · H-M2 2 (true) · H-M3 4 (edges) · H-M4 = A3 3 (grid) · H-M5 1 (16,385). OWN H-M6 (`max(5, …)`
dropped from the grid) SURVIVES — EQUIVALENT: under the row bound last x 5 <= 5,242,880 < 20,000,000, so it never moves a verdict.

## Census
`lodestar.intake.take` over the 71 tracked schedules (42 MSPDI + 29 .mpp converted live): pristine 71 READ, T 71 READ; diff only the
58 converter-path lines; "census IDENTICAL after path normalisation".

## Pins moved (§8, R1 rows only; R2 moved none), old lines kept in comments, R-89 / R-177 the reason
test_schedule_read.py: [a declared encoding…] and [a byte that is not UTF-8…] leave _G14_READ_BY_BOTH into _G14_OVERRULED under
NEW ::test_a_bad_value_where_the_product_passes_over_it_is_refused_by_name_where_r_89_overrules_g14 (product still reads: asserted);
::test_bytes_that_are_not_a_schedule_are_refused_by_name [no-such-code] / [utf-7] -> the OTHER-ENCODING sentence; ::test_a_declared_
encoding_is_not_read_and_a_byte_that_is_not_utf_8_is_replaced RENAMED ..._is_refused_by_name (product's "Caf� fa�ade" kept as contrast).
test_lodestar_intake.py ::test_utf_16_with_no_mark_is_refused_by_name_never_read[le]/[be]: premise lines -> refusal == typed sentence.
Every expected sentence typed in the test, never read off the module.

## Gate
ruff check . "All checks passed!" · ruff format --check . "2505 files already formatted" · mypy src/ (2.3.1) AND mypy 2.5.0 (CI's,
isolated venv) "Success: no issues found in 195 source files" · bandit -q -r src exit 0 · 201 non-browser files naming a changed
thing, one per pytest on T: 6,072 passed, 11 failed = 6 py310 + 2 pyz + 1 installer wheel (all REBUILD NEEDED; py310 23 passed and
pyz 36 passed on the rebuilt copy) + 2 pdfdetach (ENVIRONMENT: same 2 on pristine) · all 29 browser-touching files naming a
changed thing (the 16 DESIGN §8 left UNVERIFIED included), one per pytest on T: 1,007 passed, 0 failed (14:33-15:08Z).

## NOTES for the lead (no ruling asked)
- DEVIATION (location only): the design's `tests/reports/test_schedule_read_encoding.py` is `tests/lodestar/test_lodestar_schedule_
  encoding.py` — schedule_page and its in-process Server import bare only under tests/lodestar.
- TEXT: a deep PDF attachment reads "That file carries no slide record…", a deep PowerPoint record "…nested deeper than any LODESTAR
  record" (DESIGN §5: a PDF attachment that is no record is passed over). One answer per carrier on both Pythons.
- read_pptx's note counting a skipped alt text never reaches the restore's sentence (pre-existing, any non-record alt text).
- The product's PDF writer (reports/pdf.py -> pdf_read) now loads session_payload too (no cycle, measured).
- An E-08 refusal on 3.10 is measured through the archive (probe), not by a test CI runs on 3.10 (W1-W2 run on the test interpreter).
- agent-proxy printed www.google.com:443 rejections during my runs: not my processes (no network code); R-98's precedent.

## UNVERIFIED
3.11 / 3.12; Windows / macOS (the member digest removes the zlib question; CI's py310 job settles it); the whole suite in one
process / CI (run per file only); Q7 / Q14 (backlog, not built).
