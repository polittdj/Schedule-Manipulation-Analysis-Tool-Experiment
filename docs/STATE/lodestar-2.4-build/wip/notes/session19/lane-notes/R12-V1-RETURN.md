# R12-V1 RETURN — first verifier (Fable) of lane R, R1 + R2 — 2026-12-17 15:10-16:13Z
status: FINDINGS (no PRODUCT; 3 TEETH; 5 TEXT; notes)      lead_ruling_needed: T1, T2, T3 (TEETH; no PRODUCT)
notes: /tmp/claude-0/s/288750596897/scratchpad/build/notes/R12-V1.md   scratch: $B/scratch/R12-V1 (P pristine, G = T copy + rebuilt archive, probes/, logs/, mut/)
T untouched: `git diff | sha256sum` 8e16066f… at start and end, 12 status lines, HEAD f197e16, LODESTAR.pyz not rebuilt (REBUILD NEEDED).

## SUMMARY
1. Diff read whole: 6 src files, every hunk inside a function DESIGN-R-v2 §9 names for R1 / R2; no R3 / R4 hunk.
2. Witnesses red on pristine, green on T's copy: encoding "13 failed, 10 passed" -> "23 passed"; bounds "18 failed, 4 passed" -> "22 passed";
   restore_api "4 failed, 16 passed" -> "20 passed"; intake "2 failed" -> "38 passed"; py310 on the pristine archive "6 failed, 17 passed"
   -> rebuilt archive "23 passed in 34.80s"; pyz "36 passed". Through the archive as a program, 3.10.20 == 3.13.18: door DIGEST 68a67ae7…
3. 53 own mutants + 6 E-20 channel mutants: 44 killed by name; 4 dismissed (equivalent / unreachable); 5 STAND (T1-T3).
4. A-1: 15 adversarial families at 1/2/4/8 MiB, 8x-size ratio 4.4-13.0 on 3.13 and 3.10 (loaded box); worst 8 MiB 2.35 s / 3.28 s.
   Fuzz: "6000 documents … disagreements 0"; damaged texts "RecursionError at limit 260: 0" (3.10, 3.11, 3.12, 3.13).
5. LAW 1: every new sentence is fixed words; archive runs "stderr -> ''", secrets in stdout/stderr all False, no file written.
   Each refusal leaves the session: "exported record unchanged: True | marking still CUI: True" (5 refusals x 2 carriers, both Pythons).
6. Census, my population (every tracked file that sniffs XML / MPP): "TOTAL … 103; READ 72; REFUSED 31" on P and G, diff EMPTY
   (task counts AND Schedule digests). 72, not 71: the builder's rule missed tests/fixtures/mspdi/NEGFLOAT_SubDay_Probe.xml.
7. Moved pins: 7 by name, 3 assert lines removed, each kept in a comment with R-177; nothing else weakened.
8. Gate: ruff "All checks passed!", format "2505 files already formatted", bandit exit 0, mypy "Success: no issues found in 195
   source files"; 62 files one-per-pytest: 61 exit 0, test_pdf_export 2 pdfdetach reds = the same 2 on pristine. 13 layout files NOT RUN by me.

## FINDINGS
T1 TEETH — A-3's grid witnesses always put the wide row FIRST and the largest row number LAST. Two non-equivalent mutants of
   session_payload._check_rows pass every test I ran (bounds + restore_api "42 passed", then the wider record set "505 passed"):
   H9 `widest = max(5, len(rows[0][1]))`, H10 `last = rows[-1][0]`. Separating inputs (T refuses both: "the record's list rows make a
   larger sheet than LODESTAR reads"; the mutant PARSES): [[1,["h"]*5],[2,["a"]*300],[100000,["b"]]] (A-3's own measured shape, the wide
   row second) and [[1048576,["b"]],[1,["a"]*20]]. Fix: two ids in W16b. Probe $S/probes/h_shapes.py; mutants $S/mut/H9-*, H10-*.
T2 TEETH (low) — the risk register's WIDTH and GRID refusals have no witness (only its row number): H11 `if rows and what != "risks"`,
   H12 `what != "risks" and len(row[1]) > LAST_COLUMN` survive "42 passed" + "505 passed". Inputs: risks rows [[1,["a"]*20],[1048576,["b"]]]
   -> T "the record's risks rows make a larger sheet than LODESTAR reads"; [[1,["a"]*16385]] -> T "…risks rows are wider than a sheet".
T3 TEETH (low) — a declared encoding no test samples: E13 `encoding.upper() not in ("UTF-8","CP1252","LATIN-1","ISO-8859-15")` passes
   the 61-test reader set and "1294 passed" of the wider reader files. W1 samples 8 names. Fix: one population case (every codec
   alias Python knows that is not spelled UTF-8 -> OTHER_ENCODING_REFUSED).
X1 TEXT — src/schedule_forensics/lodestar/intake.py module docstring l.26-29 (NOT in the diff) is untrue since R1: "the reader would read
   it, and garble every letter outside ASCII without a word". Measured, the reader alone on UTF-16 with no mark holding "Café":
   P "READ 16 tasks; names […'Caf뿯½']" -> T "REFUSED The file's bytes are not UTF-8 text…" (ASCII-only: READ, names right, both).
X2 TEXT — session_payload.py's MAX_JSON_DEPTH comment and test_session_payload_bounds.py's docstring: "3.13's only past about 20,000".
   Measured: "3.13.18 deepest array nesting json.loads reads: 9998" (3.12.3 9,997; 3.11.18 993; 3.10.20 994).
X3 TEXT — test_w13_one_answer_whatever_the_interpreters_recursion_limit claims "a 3.10-like parser": at setrecursionlimit(400) a
   1,100-deep text is "RecursionError" on 3.11.18 and "parsed" on 3.12.3 / 3.13.18. On 3.13 it is the plain refusal test (my D14,
   the check moved after the parser, passes it; py310 W10 kills D14).
X4 TEXT — the three _check_rows sentences carry no "default words, the operator's to change" mark in src (the other three new
   sentences do; the bounds test's docstring marks all).
X5 TEXT — test_schedule_read.py::test_a_bad_value_where_the_product_passes_over_it_refuses_nothing: its "Seen red" still describes
   the two cases that left its population.
N1 NOTE — census population 72 READ, not 71 (above). Conclusion unchanged.
N2 NOTE — Q14's class (BACKLOG) also at the PowerPoint door: a 61,633-byte deck, one alt text of 60 MiB of "[]": P "read_pptx 0.66s"
   -> T "read_pptx 13.74s" (loaded box). Bounded by pptx_read's 64 MiB budget.
N3 NOTE — the 20,000,000-cell budget is per row set; a Compare record has three (prior, current, risks). At 1/10 scale: 1 set
   "render 2.96s … peak RSS 364 MB", 3 sets "render 10.04s … 412 MB": time adds, memory does not. Q15 was ruled on one grid's cost.
N4 NOTE — the Excel carrier's record does NOT pass _check_rows (restore_export -> payload_from_sheets -> check_format only); bounded
   by RESTORE_COLUMNS 13 x 1,048,576 = 13,631,488 < 20,000,000. Nothing pins that product.
N5 NOTE — builder's N3 confirmed, and it is a change on 3.13: a record-less deck with one 3,000-deep alt text restored "4 item(s)"
   on pristine 3.13 and restores "3 item(s)" on T, with no word (read_pptx's note never reaches the toast). By DESIGN §5.
N6 NOTE — W15[10**400] goes red on pristine at the toast (2.6 s): the hang itself is never run by a test.
N7 NOTE — dismissed survivors: E8 decode("utf-8") (differs only on a doubled mark handed to the reader alone; the sniff refuses it),
   D2b / D3b (RecursionError in the except tuples: unreachable behind the scan), H14 max(5,…) (the builder's H-M6).
N8 NOTE — 3.11.18 and 3.12.3 measured (§12's UNVERIFIED): e08 DIGEST d844111b… and the fuzz lines equal 3.10 / 3.13.
   UNVERIFIED: a 3.10.0-3.10.6 (no int-digits limit) would answer a 5,000-digit row number "numbered outside" where 3.10.20 says
   "the record is not JSON"; both refuse. Not installed here.
N9 NOTE — premise attacked and SURVIVED: the .mpp door hands the reader UTF-8 whatever the JVM's default charset (US-ASCII forced:
   "READ 2125 tasks 88b7b969c434832b … declared:UTF-8 nonascii:41" = the census line). E-20's witness: 4 one-channel 3.10-only
   mutants RED, 2 same-members-other-deflate mutants "1 passed" (the member digest's purpose).
C1 CI — REBUILD NEEDED: T's LODESTAR.pyz is f197e16's; py310 / pyz lockstep reds until the lead rebuilds (my rebuilt copy: 23 / 36 passed).
C2 CI — test_pdf_export's 2 pdfdetach reds are this machine's: "2 failed, 40 passed" on pristine too.

## UNVERIFIED by me
The 13 layout / render files and the 29 browser files (the builder's battery: testimony); tests/installer; the whole suite; Windows
and macOS; the workbook export AT the budget (design's 22.7 s / ~3 GB: my 1/10- and 1/4-scale runs agree); 3.10 patch levels < 3.10.7.
## For memory (the main session decides): nothing new about the user or the project's standing rules. No memory note was used.
