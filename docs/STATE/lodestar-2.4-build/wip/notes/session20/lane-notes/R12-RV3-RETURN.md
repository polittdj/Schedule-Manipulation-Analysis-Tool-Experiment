# R12-RV3 RETURN — the re-verify (Fable) of R12-FIX4 (F-MEM built; T-A..T-E witnessed; X-2 / X-3) — 2026-12-18 01:09Z-01:45Z
status: HOLDS. 0 PRODUCT. 0 decisions moved, 0 sentences moved. 2 TEETH (low, backlog), 1 TEXT (low), notes.   lead_ruling_needed: (empty)
MY READING of ADR-0564 for the empty field: no mutant survives a LAW 1 / LAW 2 / numbers guard. The two survivors are a COST-only mutant of the new
scan (decisions equal, memory flat) and a budget edge on a PRE-EXISTING reader line outside the lane's diff — stage E's costed backlog.
notes: $B/notes/R12-RV3.md   runs: $B/runs/R12-RV3/   probes (all mine): $B/scratch/R12-RV3/probes/   carriers: $B/scratch/R12-RV3/carriers/
copies: $B/mut/R12-RV3/{P0 = f197e16, TB = + R12-final patch (pre-fix), TN = + R12-final2 patch (== T; archive rebuilt in the copy), m/<id> mutants}
T UNTOUCHED: HEAD f197e168…, 14 status lines, `git diff HEAD` sha256 400a854e41fe… at start and end, LODESTAR.pyz cd95d89d… (f197e16's: REBUILD NEEDED).

## PATCH == T
`git archive f197e16` + `git apply patches/R12-final2-on-f197e16.patch` -> `sha256sum -c` of ALL 3,687 tracked files of T: 0 mismatches; file lists equal;
the patch's sha256 == `git diff HEAD | sha256sum` in T (400a854e41fe…); no untracked file in T. The fix (TB -> T): 6 files; src by AST unit =
session_payload.py `_JSON_TOKEN`, `json_too_deep` changed, `_ESCAPES_PER_MATCH`, `_JSON_STRING_REST` new, 90 units unchanged; intake.py's docstring.

## (a) F-MEM IS GONE (my carriers, the archive as a PROGRAM, a fresh server per carrier, VmHWM of the server)
PEAK RSS, MB, 3.13.18 / 3.10.20 (the same status and sentence on all three trees; stderr 0 B):
| carrier (upload; JSON text carried) | f197e16 | TB pre-fix | T |
| rec79.pptx (18,629 B; record 8.00 MiB) | 67 / 61 | 544 / 668 | 67 / 62 |
| big319.pdf (32,674 B; attachment 31.90 MiB of `\\` pairs) | 121 / 115 | 2,069 / 2,576 | 121 / 116 |
| bigq319.pdf (the same of `\"` pairs) | 121 / 115 | 2,069 / 2,576 | 121 / 116 |
| alt30.pptx (40,752 B; alt text 30.00 MiB) | 162 / 156 | 1,985 / 2,461 | 162 / 157 |
| alt60.pptx (71,151 B; alt text 60.00 MiB — the worst case the other verifier extrapolated at ~3.9 GB) | 312 / 306 | not run | 312 / 307 |
UNDER RLIMIT_AS 1,500 MB (3.13 and 3.10 alike): TB "500 LODESTAR hit an unexpected error." on both PDFs (peak 1,210 / 1,221 MB) AND on alt30.pptx
(1,242 / 1,252 MB — the alt-text door too); T and f197e16 "200 Nothing restored from big319.pdf: the record is larger than any slide's." (121 / 116 MB)
and alt30 "200 Restored…". After each TB 500 the server lived (next request 200, session the same).
IN-PROCESS (one scan in a child; RSS over the RSS before / tracemalloc peak): 1 MiB of `\\` pairs TB +59.9 MiB / 79,365,740 B (3.13), +75.8 MiB /
100,191,772 B (3.10); T +0.0 MiB / 36,487 B and 46,905 B. 8 MiB: TB +488.0 / +615.7 MiB; T +0.0. T at 32 MiB: +0.0 MiB, 36,487 / 46,905 B. T's largest
tracemalloc peak over 13 families x (1, 8 MiB) x 2 interpreters: 54,151 B (no growth with size: 39,769 B at 32 MiB). 3.11.18 / 3.12.3: T 36,375 / 36,367 B,
TB 79,365,692 / 79,365,668 B. FIX4's figures reproduce to the byte.

## (b) NO DECISION AND NO SENTENCE MOVED (my differential, my corpus; one digest per corpus on 3.13.18 and 3.10.20)
Judges: TB's real function; T's real function and T's own module re-compiled at K = 1, 2, 3, 7; MY reference scanner (str.find jumps, written from the old
token's rule); on valid JSON `json.loads` + the parsed value's depth.
| corpus | checks | deep / not | T != TB | TB != REF | REF != json.loads depth |
| 12,000 VALID docs (my serializer: 12 escape forms, strings of 0..2,049 escapes around every multiple of 256, depth 0..90) | 72,000 | 43,461 / 28,539 | 0 | 0 | 0 |
| 12,000 DAMAGED (11,166 not JSON) | 72,000 | 30,893 / 41,107 | 0 | 0 | — |
| 427,716 BOUND shapes (19 counts x 13 units x 3 fillers x 18 tails x 4 befores x 8 afters) | 431,316 | 109,636 / 321,680 | 0 | 0 | — |
| EXHAUSTIVE length 0..8 over `" \ [ ] <nl> a` x limits 0..3 x (T, T@K=1,2,3) | 8,062,156 | 1,257,590 / 6,804,566 | 0 | 0 | — |
| the same to length 9 (3.13 only): 12,093,235 texts | 48,372,940 | 8,067,615 / 40,305,325 | 0 | 0 | — |
| 400,000 RANDOM escape-heavy texts x 5 limits x (T, T@K=1,2,3,7) | 2,000,000 | 976,861 / 1,023,139 | 0 | 0 | — |
| parse_payload: 12,000 records -> the sentence or the value's digest (9 answer kinds) | 12,000 | | 0 | | |
AT THE DOORS: 246 cases (record depth 56..100,000; strings of 255 / 256 / 257 / 511 / 512 / 513 / 5,000 escapes x 3 kinds holding brackets, before a deep
value, damaged by backslash-newline, never ending; a deep value after 1.2 MiB of escaped quotes; PDF, alt text, /api/title; every slot's rows; the workbook
reader's row words at three doors; ten schedule encodings at two doors): T 3.13 == T 3.10 == TB 3.13 == TB 3.10 on (status, sentence, session moved, echo):
"0 differ". (T vs f197e16: 142 differ — the lane's own refusals.)

## (c) TIME STILL LINEAR (22 families, 1 / 2 / 4 / 8 MiB, min of 3, T and TB interleaved)
3.13.18: x8 size -> x6.6 .. x9.1 time; worst family per size T 0.154 / 0.252 / 0.504 / 1.014 s (TB 0.155 / 0.290 / 0.538 / 1.080 s).
3.10.20: x7.2 .. x8.8; worst T 0.170 / 0.339 / 0.773 / 1.411 s (TB 0.194 / 0.389 / 0.735 / 1.519 s). T / TB at 8 MiB: escape strings 0.23-0.54,
brackets 0.83-1.02, strings at the bound (255 / 256 / 257 / 513 escapes) 0.96-1.12, short strings 1.16-1.26, `"\<nl>` 1.44-1.66, text with NO token 3.1-3.6.

## (d) MUTANTS (a copy of T's src each, one exact replacement asserted once, module path asserted, T's tests run in the copy)
BOTH VERIFIERS' SURVIVORS — all RED BY NAME on T:
 H13c -> 8 failed: test_t_a_a_compare_deck_whose_record_numbers_a_slot_s_row_outside_a_sheet_is_refused[prior], [current] + test_t_a_every_list_slot…[prior|current x 3]
 D14 -> test_w13_the_scan_reads_the_whole_text…[after 1 MiB] x2 (+ W15m x4) · D14b -> the same test x4
 S6c -> test_w1…[UTF-8 declared xUTF-8] + test_w2_the_upload_door…
 H12e (= the other run's H15, MAX_PADDED_CELLS 20,000,001) -> test_w16b…[21 x 952,381] + T-A [list|prior|current-larger]
 X7 (= the other run's X3, `<=` -> `<`) -> test_x1…[a row number repeated past 1,000], [a row with no r= after a row, then that row's number again]
MINE: 23 of the new scan — 18 RED BY NAME (unbounded repeat -> W15m x4; bound 4,096 / 1,000,000 -> W15m + the pin; bound 255 -> the pin; group 4 without
its lookahead; a lone backslash taken for an escape; the REST not consuming / not knowing the closing quote; the rest loop on the wrong group; resume at
rest.start() / end() + 1 / end() - 1; break on a closed string; the quote required; a closer not counted; `.` taking a newline in the token / in the REST;
a bracket past 1,000,000 characters not counted); A15 (`finditer(text)`: the scan never ends) "TIMEOUT after 150 s" — red as a hang, not by name;
A11 / A12 / A13 SURVIVED and are EQUIVALENT, by instrument: "texts 2,037,483; REST.match calls 72,083: returned None 0, matched empty 0, called where no
escape is next 0; search() differs from match() 0; the {0,K} rest differs from the {1,K} rest 0"; A14 SURVIVED (TEETH-1 below).
Beside the scan: S6d, S6e, H12f, H12g RED BY NAME; XB SURVIVED (TEETH-2 below).
RED-FIRST: T's tests on TB's src: bounds "5 failed, 63 passed" = W15m flat-memory x4 + the pin (by AttributeError: its teeth are the bound mutants).

## (e) LAW 1 (the same 246 door cases, a sentinel in every tampered value)
T, 3.13 and 3.10: 200 x 233, 400 x 7, 500 x 6 — the six are R-189's disclosed N-2 shapes only (r="²", r= of 4,301 digits, at three doors: session same,
no echo), the SAME six on TB and at f197e16's own door. No other 500; none under the 1,500 MB limit. The session moved only in the 40 cases that restore
or read; every refusal left it the same. Echo: 1 — R-189's N-1 (a slot's name, 20 characters), the same on TB and f197e16. stderr 0 bytes; no sentinel
in anything the program wrote. Sentences T == TB word for word.

## (f) ANTI-WEAKENING + GATE
Tests TB -> T: +32 / -0, +6 / -0, +178 / -3, +10 / -0 lines; the 3 removed lines are the bounds module docstring's X-3 figures; asserts 78 -> 85 and
25 -> 42; no test function gone; the one changed body is W16b's parametrize list (one case added); no skip / xfail added.
Statics ON T (no cache written): ruff check "All checks passed!"; format "2505 files already formatted"; bandit exit 0; node --check exit 0;
mypy 2.3.1 AND 2.5.0 "Success: no issues found in 195 source files".
Tests on TN (== T, the archive rebuilt in the copy: 1,964,859 B, `--check` current), one file per pytest, module path printed: the lane's 11 files —
bounds 68, xlsx_read_numbered 79, schedule_encoding 28, restore_api 30, py310 23 (3.10.20 + 3.13.18), pyz 36, intake 38, server 197, zip_bomb 3,
test_schedule_read 420 passed, audit_20260923_imp 9 xfailed — and the callers' population (21 files): 1,147 passed, 20 exit 0; test_pdf_export
"2 failed, 40 passed" = the two pdfdetach tests, the same 2 with f197e16's src. W15m under pytest-cov (--cov-branch): passed.
TEXT measured: X-2 true (all-ASCII UTF-16 LE / BE, no mark: declaring UTF-8 / nothing READ 6 tasks, names right; declaring UTF-16 REFUSED by the reader's
sentence). X-3 true (3.10.20 and 3.11.18: 994 at top level, 973 from 20 frames deeper; 3.12.3 9,997 and 3.13.18 9,998 at 0 / 20 / 200 / 900 frames —
"wherever it is called" holds at four depths: FIX4's NOTE-3 closed).

## FINDINGS
TEETH-1 (low, cost only) — nothing holds the REST's chunk size. A14 (`_JSON_STRING_REST` built with `{1,1}`: one escape per match) passes all 68 tests of
  the bounds module: "68 passed in 8.73s". Decisions equal, memory flat, but 8 MiB of `\\` pairs 0.131 -> 0.990 s, `\"` 0.134 -> 0.911 s. The pin holds
  the constant, not the REST's use of it. Fix (tests only): assert `"{1,256}" in spl._JSON_STRING_REST.pattern`, or count the REST's matches on one string.
TEETH-2 (very low; a PRE-EXISTING line outside the diff: f197e16 xlsx_read.py:274 / 308) — the READER's own budget edge is not pinned to the cell:
  XB (`_MAX_PADDED_CELLS = MAX_PADDED_CELLS + 1`) "150 passed" (numbered + zip_bomb + bounds). T-D as ruled is closed (H12e red by name through the
  record side); this is its twin on the workbook reader's side.
TEXT-1 (low) — W15m's docstring cites "probes/door_mem.py", a scratch probe not in the repository (FIX4's own NOTE-4). Its figures hold by my door run
  (a 32,674 B PDF: 121 MB -> 2,069 MB on TB). Drop the path or commit the probe as *.py.txt.
NOTE-1 (cost; wider than FIX4's NOTE-1 says) — the slower class is not only bare backslashes: ANY text outside a string that is no bracket (letters,
  digits, spaces — a pretty-printed record's indentation) scans 3.1-3.6x slower than TB per byte (8 MiB of letters 0.065 -> 0.235 s on 3.13). Never the
  worst family. At the door: a 60 MiB alt text of letters f197e16 0.44 s / TB 0.96 s / T 2.46 s; of bracket pairs 0.46 / 10.07 / 9.74 s (R-184 N2's
  shape, unchanged). Joins Q14's backlog.
NOTE-2 — under the 1,500 MB limit TB answered 500 at the alt-text door as well as the PDF door (the other verifier reported the PDF); both 200 on T.
NOTE-3 — R-189's N-2 six 500s are now measured at f197e16's own door too (pre-existing, confirmed at the door, not only in the reader).
NOTE-4 — two of my mutants are red by ONE test only, the 600-text oracle test: A9 (resume one character late) and A16 (the closing quote required —
  W15a's clock can no longer see it: the bound caps a re-scan at 256 escapes, so ATTACK-R A-1's quadratic cannot come back on this token).
NOTE-5 — A15 (the scan never ends) is caught only as a hang: the suite has no per-test timeout.
NOTE-6 — TB's `match.group()` copied each string (one plain 8 MiB string: +8.0 MiB, 8,390,488 B); T reads `match.lastindex` (2,077 B).
C-1 — REBUILD NEEDED at carry-in (LODESTAR.pyz carries session_payload.py); on the rebuilt copy py310 23 / pyz 36 passed.

## UNVERIFIED (what would settle each)
- TB's own peak for the 60 MiB alt text (not run: ~3.9 GB on a shared machine); T's is measured (312 / 307 MB = f197e16's).
- The 13 browser files of the callers' population, the whole suite in one process, Windows and macOS (W15m's tracemalloc figures there): the stage join / CI.
- pytest on 3.10 in-process (no pytest for 3.10 here): held through the archive (py310 23 passed) and my 3.10 probes (differential, doors, memory, time).
- FIX4's 118-file battery was not re-run whole by me (30 unique files were).
- The 12,093,235-text exhaustive run on 3.10 (length 0..8 ran on both interpreters with one digest).
For memory (the main session decides): nothing new about the user. No memory note was used.
