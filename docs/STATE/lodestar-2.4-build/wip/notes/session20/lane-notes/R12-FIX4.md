# R12-FIX4 notes (started 23:39Z 2026-12-17)
Read whole: S19-ROUND2.md, LEAD-RULINGS-A185 (R-175..R-187), LEAD-RULINGS-A186 (R-188, R-189), this tree's R12-V2-RETURN,
the other run's R12-V2-RETURN + R12-V2.md. T = $B/wt/R12, HEAD f197e16, `git diff HEAD | sha256sum` 992d409e… == patches/R12-final-on-f197e16.patch.
P0 = $B/mut/R12-FIX4/P0 = `git archive f197e16 src tests` (pristine).

## QC-3 step 0 — F-MEM REPRODUCED on T (23:40Z), before any edit
probes/scan_mem.py (in-process, a VALID JSON text {"lodestar":{"x":"<escape pairs>"}}, clear_refs then VmHWM - VmRSS):
  3.13.18 T: `\\` 1 MiB +60.5 MiB, 2 MiB +121.0 MiB; `\"` 1 MiB +60.5, 2 MiB +121.0 (0.05 / 0.09-0.11 s)
  3.10.20 T: `\\` 1 MiB +76.8, 2 MiB +153.6; `\"` 1 MiB +76.6, 2 MiB +153.1
  tracemalloc (3.13, 1 MiB `\\`): peak 75.69 MiB  -> tracemalloc SEES the sre stack: a deterministic witness is possible.
probes/door_mem.py (LodestarServer over real HTTP in-process; a real Timeline deck's record + "x": 4M backslashes, json.dumps):
  pptx (record 7.9 MiB, upload 18 KB): T peak +508 MiB / P0 +34 MiB; both 200 "Restored the Timeline slide from Program list.xlsx: 4 item(s). …"
  pdf  (attachment 31.9 MiB, upload 32 KB): T peak +2010 MiB / P0 +79 MiB; both 200 "Nothing restored from big.pdf: the record is larger than any slide's."
=> F-MEM holds on this tree. Proceeding to BUILD (R-190).

## Candidates (probes/candidates.py), DIFFERENTIAL vs T's scan (probes/diff.py; runs/diff313.txt, diff310.txt, diff313_E3.txt)
Population: 20,000 random VALID JSON docs (json.dumps, ensure_ascii both ways, indent None/1, strings from a pool with \, ", brackets,
newline, U+2028, lone surrogates, astral, NUL, \u0022 text; every third with a 55-75 deep chain) + 4,000 DAMAGED (insert/delete/
truncate, runs of 1-5 backslashes before " / newline / [ / a / end, trailing lone backslash) + EXHAUSTIVE every string of length
0..8 over {", \, [, ], newline, a} at limits 0, 1, 2 (6,046,617 checks with the docs) + named edges (unterminated, "\ at end,
"\<newline>[[, \u0022, surrogate-pair escapes, depth witnesses, 1,000 escaped quotes unterminated, 1,001 quotes). Both verdict sides seen.
T's verdict digest 548ffc312cbedb56 on 3.13.18 AND 3.10.20 (one answer).
  B  (other run's (B) two-state over \\.|["[]{}]) : 23,561 disagreements — a "\<newline>" inside a string: T ENDS the string there
                                                    ('.' excludes newline), B stays inside. NOT verdict-equal on damaged texts.
  E0 (other run's (E) as written, strip \\ then \" globally): 99,747 disagreements (an escape pair outside a string / phase).
  E1 (one copy, \\ blanked; string end by lookbehind)  : 0 (3.13 and 3.10)
  E2 (no copy; runs of >=2 backslashes paired in Python): 0 (3.13 and 3.10)
  E3 (T's own token, escape repeat BOUNDED {0,K}; a string past K escapes continued match by match): K=256, 1, 2, 3: 0 each (3.13).
So the other verifier's (B) and (E) — verdict-equal on its 4,000 VALID docs — would MOVE refusal sentences on damaged texts
("not JSON" vs TOO_DEEP): rejected by measurement.

## X-3 measured (probes/depth_limit.py): deepest array nesting json.loads reads, top level / 20 frames deeper:
3.10.20 994 / 973; 3.11.18 994 / 973; 3.12.3 9,997 / 9,997; 3.13.18 9,998 / 9,998. The comment's "993 on 3.11" is not this machine's.

## Choice (by measurement): E5 = T's own token, escape repeat bounded {0,256}, a lastindex-coded token, rest by _JSON_STRING_REST
Timing, min of 3 interleaved, 4 MiB, 3.13 (runs/bench313_4mib.txt): WORST family T 0.586 s | E1 0.928 | E2 0.892 | E3 0.869 | E4 0.553 | E5 0.580.
E1/E2/E3 are exact and flat but ~1.5x T on bracket-dense text (search-per-token / span bookkeeping); E2 also 4x T on "\\a" runs.
E4/E5 keep T's one-finditer-per-token loop (lastindex, no group() copy) and match T's worst. E5 puts "the bound stopped me" in the
regex (group 4 = lookahead \\.), so the loop has no character tests. Memory (tracemalloc, 1 MiB of escapes): T 79,365,740 B (3.13) /
100,191,772 B (3.10); E5 36,487 B / 46,905 B, constant in the text's size (K=1: 2,208 B). E1 holds one copy of the text (+1x).
Chosen: E5 — exact (0 / 6,070,631 checks + 24,014 parse_payload answers, 3.13 and 3.10, also at K=1,2,3), flat (<=K frames),
worst time = T's. Code in T: session_payload.py `_ESCAPES_PER_MATCH = 256`, `_JSON_TOKEN`, `_JSON_STRING_REST`, `json_too_deep`.
The tree's module (not a copy) re-run: probes/diff_mod.py vs TB (= T before this fix, loaded by path): runs/diffmod313.txt,
diffmod310.txt: MOD 0, MODk1 0, MODk2 0, MODk3 0 disagreements; parse_payload answers 24,014 compared, 0 differ (3.13 and 3.10).

## Red-first (RED = TB src + T's new tests; runs/bounds_RED313.txt, w15m_310.txt)
pytest bounds on RED 3.13: 5 failed / 63 passed: the 4 W15m 1 MiB witnesses ("the scan held 79,365,740 bytes …"; u-escapes 26,709,216)
+ the bound pin (no name). On T: 68 passed. 3.10 (no pytest: probes/w15m_310.py, the witness's own body): T 46,905 B PASS x4;
RED 100,191,772 / 33,533,398 B FAIL x4.

## Mutants (probes/mutate.py: a copy of src+tests per mutant, one exact replacement asserted once, module path asserted in the copy)
runs/mutants_a.txt, mutants_b.txt — every one RED BY NAME:
 OLD (TB's session_payload: the old token) -> W15m 1 MiB x4 + pin    K1 (repeat unbounded `*`) -> W15m 1 MiB x4
 K2 (group 4 ignored: no continuation) -> W15m ends-where x10 + oracle    K3 (one rest only, `while`->`if`) -> ends-where 1000 x2 + oracle
 K9 (lookahead \\ not \\.: a backslash before a newline taken as "goes on") -> ends-where 255/256 x6 + oracle
 D14 (scan cut to 1 MiB) -> T-B "after 1 MiB" x2 (+ W15m by its slice copy)   D14b (cut to 64 KiB) -> T-B x4
 H13c (_check_rows for slot "list" only) -> T-A in-process prior/current x6 + Compare restore door [prior], [current]
 H12e (MAX_PADDED_CELLS 20,000,001) -> W16b "21 x 952,381" + T-A larger x3
 S6c (endswith("UTF-8")) -> w1[UTF-8 declared xUTF-8] + w2 (door: "Read Schedule.xml: 16 tasks.")  [w4 red in ANY copy: no 00_REFERENCE_INTAKE, 29 < 42 — environment, also red on an unmutated copy]
 X7 (`<=` -> `<`) -> x1[a row number repeated past 1,000] + x1[a row with no r= after a row, then that row's number again]

## Memory after the fix (00:00-00:05Z)
In-process RSS per family (runs/perfMOD_313.txt, perfMOD_310.txt; one child per cell; clear_refs then VmHWM-VmRSS): the tree's
json_too_deep +0.0 MiB on all 14 families at 1/2/4/8 MiB, both interpreters; T's scan up to +490 MiB (3.13) / +610 (3.10) at 8 MiB.
THE DOOR, in-process LodestarServer over HTTP, 3.13 (runs/door_after.txt):
| carrier | T (fixed) | TB (T before) | P0 (f197e16) | answer (identical on all three) |
| pptx record 7.9 MiB (18 KB upload) | +34 MiB | +508 MiB | +34 MiB | 200 "Restored the Timeline slide from Program list.xlsx: 4 item(s). …" |
| pdf attachment 31.9 MiB (32 KB)    | +79 MiB | +2,010 MiB | +79 MiB | 200 "Nothing restored from big.pdf: the record is larger than any slide's." |
THE ARCHIVE AS A PROGRAM (probes/arch_door_mem.py; ARCH = full copy of T, archive rebuilt 1,964,859 B; ARCHB = the same with TB's
session_payload, rebuilt 1,962,859 B; R12 = T's committed archive = f197e16's), pdf 31.9 MiB, server VmHWM (runs/arch_door.txt):
  3.10.20: ARCH +80 MiB | ARCHB +2,540 MiB | f197e16 +79 MiB   — all 200, the same sentence, stderr 0 bytes
  3.13.18: ARCH +80 MiB | ARCHB +2,030 MiB | f197e16 +80 MiB

## A-1 time table (probes/bench_mod.py: T's scan vs the tree's json_too_deep, min of 3 interleaved, 14 families; runs/a1_313.txt, a1_310.txt)
WORST family per size:   3.13.18  1 MiB T 0.136 / FIX 0.123 s | 2 MiB 0.217 / 0.197 | 4 MiB 0.522 / 0.505 | 8 MiB 0.987 / 0.974
                         3.10.20  1 MiB T 0.160 / FIX 0.162 s | 2 MiB 0.322 / 0.306 | 4 MiB 0.670 / 0.613 | 8 MiB 1.348 / 1.232
Linear: every family x2 per size doubling. Per family at 8 MiB (3.13): escape families FIX 0.32-0.44x T; brackets / saw / quotes
0.90-1.01x; short strings 1.10x; "a\<newline> strings 1.49x (0.567 s); backslashes OUTSIDE any string 3.57x (0.058 -> 0.206 s: the
grouped alternation loses re's first-character skip; a leading (?=["[\]{}]) restores it but costs bracket-dense text — not taken).
The worst family is no worse than T's at any size (3.10 1 MiB: 0.162 vs 0.160, within noise).

## TEETH (tests only) and TEXT
T-A: bounds `test_t_a_every_list_slot_s_rows_are_held_to_a_sheet_by_the_slot_s_own_name` (3 slots x 3 refusals, each beside a
  well-formed other slot, both orders) + restore_api `test_t_a_a_compare_deck_whose_record_numbers_a_slot_s_row_outside_a_sheet_is_refused`
  [prior], [current] (a real Compare deck, row 2 = 10**400; toast, session untouched, /export/xlsx/onepager-compare 200). H13c RED by name.
T-B: bounds `test_w13_the_scan_reads_the_whole_text_…` (after 100 KB / after 1 MiB x letters / escaped quotes). D14, D14b RED.
T-C: encoding DECLARED_OTHER + xUTF-8, UTF-8x, UTF-80, UTF.8. S6c RED (w1[UTF-8 declared xUTF-8], w2).
T-D: W16b + "21 x 952,381" (20,000,001). H12e RED.
T-E: xlsx_read_numbered X1 + "a row number repeated past 1,000" (7,000 / 7,000) and a counted-on repeat (r=7, no r=, r=8). X7 RED.
X-2 (intake.py docstring) — MEASURED first (probes/x2.py on T): all-ASCII UTF-16 LE/BE no mark: declares UTF-8 / nothing / no decl
  -> READ 16 tasks; declares UTF-16 / utf-16le -> REFUSED (OTHER_ENCODING). Sentence now says exactly that.
X-3 (MAX_JSON_DEPTH comment + bounds docstring) — MEASURED (probes/depth_limit.py): 3.10 994/973, 3.11 994/973, 3.12 9,997/9,997,
  3.13 9,998/9,998 (top level / 20 frames deeper). Now: "9,998 on 3.13 and 9,997 on 3.12 wherever it is called; on 3.11 and 3.10
  about 1,000 … 993 to 995 at a script's top level, 972 or 973 from 20 frames deeper".
Anti-weakening: no existing assert deleted or changed (diff of tests vs T-before: additions only, plus docstring lines — see below).

## Gate in T (00:09Z): ruff check . "All checks passed!"; ruff format --check . "2505 files already formatted"; mypy 2.3.1 and
2.5.0 (DD-FIX2's venv, read-only use) "Success: no issues found in 195 source files"; bandit -q -r src exit 0. (runs/statics.txt)
Archive COPY (ARCH, rebuilt 1,964,859 B, carries _ESCAPES_PER_MATCH): test_lodestar_py310.py 23 passed; test_lodestar_pyz.py 36 passed.
Patch: patches/R12-final2-on-f197e16.patch (private copy of T's index; sha256 400a854e…); `git archive f197e16` + `git apply` ->
14 of 14 files byte-identical to T, src/ and tests/ trees identical (diff -rq).

## RESUME (second R12-FIX4, 00:40Z 2026-12-18; the container restarted ~00:40Z — `uptime` 1 min at 00:41Z)
State found: T `git diff HEAD | sha256sum` 400a854e… == patches/R12-final2-on-f197e16.patch (so the save above was COMPLETE);
TB re-proved = `git archive f197e16` + R12-final patch (diff -rq src tests: empty). T vs TB: session_payload.py (the scan +
comments), intake.py (X-2 docstring), 4 test files (additions only; bounds' module docstring: 3 lines replaced = X-3 text).
Battery (runs/R12-FIX4/battery/INDEX.txt): 109 of 118 files run, NO "DONE" — cut by the restart; 9 tests/web files owed.
QC-3 re-run by ME (probes2/mem2.py, module imported from <tree>/src, path asserted; runs/R12-FIX4/resume/qc3_inproc.txt):
  3.13.18 TB: 1 MiB `\\` +59.9 MiB RSS, 2 MiB +122.4; `\"` the same; tracemalloc 1 MiB 79,365,740 B.  T: +0.0 / +0.0; 36,487 B.
  3.10.20 TB: 1 MiB +75.7, 2 MiB +153.5; tracemalloc 100,191,772 B.  T: +0.0 / +0.0; 46,905 B.
Door (probes/door_mem.py READ whole, re-run; runs/R12-FIX4/resume/qc3_door.txt), 3.13.18, server in-process over HTTP:
  pptx 7.9 MiB record (18 KB): TB +508 MiB | P0 +34 | T +34 — all 200 "Restored the Timeline slide from Program list.xlsx: 4 item(s). …"
  pdf 31.9 MiB attachment (32 KB): TB +2,010 MiB | P0 +79 | T +79 — all 200 "Nothing restored from big.pdf: the record is larger than any slide's."
=> F-MEM REPRODUCED on T-before (TB) vs pristine, and GONE on T. Earlier run's figures reproduce to the MiB.
Differential RE-RUN by me (runs/R12-FIX4/resume/): the earlier probes/diff_mod.py (READ whole: T module vs TB by path, + K=1,2,3
recompiles) 3.13.18 AND 3.10.20: valid 20,000 / damaged 4,000 (both verdicts seen) / exhaustive 6,046,617; TB digest 548ffc312cbedb56
on both; MOD, MODk1, MODk2, MODk3 0 disagreements; parse_payload 24,014 answers, 0 differ.
MY OWN probes2/diff2.py (independent char-by-char oracle; strings of 0,1,255,256,257,511,512,513,768,1000,1500 escapes x 7 escape
kinds x 9 tails ("", ", \, \<nl>, \\<nl>, \", <nl>, [, ]) around 63/64/65-deep values + 20,000 random valid docs with long runs
+ 20,000 damaged twins): scan checks 179,404 T!=TB 0, TB!=oracle 0, both sides; parse_payload 44,851 T!=TB 0 (6 sentence kinds);
digest b8d32649d9c53758 on 3.13.18 == 3.10.20.
X-2 re-measured (probes/x2.py READ whole; resume/x2.txt): all-ASCII UTF-16 LE/BE, no mark: declares UTF-8 / nothing / none -> READ
16 tasks; declares UTF-16 / utf-16le -> REFUSED "The file declares a text encoding other than UTF-8; …". Docstring matches.
X-3 re-measured (probes/depth_limit.py; resume/depth.txt): 3.10.20 994 / 973; 3.11.18 994 / 973; 3.12.3 9,997 / 9,997; 3.13.18
9,998 / 9,998 (top level / 20 frames deeper). Comment's ranges cover mine + the other runs' (993, 995, 972).
Statics in T (resume/statics.txt): ruff 0.16.9 check "All checks passed!", format "2505 files already formatted", bandit exit 0.
ARCH (copy): src + tests == T (diff -rq empty); build_lodestar.py --check "lodestar/LODESTAR.pyz is current (1,964,859 bytes)".
Mutants RE-RUN by me (probes2/mutate2.py = probes/mutate.py READ whole + my M1-M3; one copy of T's src+tests each, one exact
replacement asserted once, module path asserted inside the copy; resume/mutants.txt) — 14 of 14 RED BY NAME:
 OLD (TB's session_payload) W15m 1 MiB x4 + the bound pin | K1 (repeat `*`) W15m x4 | K2 (group 4 ignored) ends-where x10 + oracle
 K3 (`while`->`if`) ends-where 1000 x2 + oracle | K9 (lookahead `\\` not `\\.`) ends-where 255/256 x6 + oracle
 M1 (`lastindex == 1` in the rest loop) ends-where x14 + oracle | M2 (`pos = match.end()`) ends-where x10 + oracle
 M3 (bound 100,000) W15m x4 + pin | D14 (cut 1 MiB) T-B after-1-MiB x2 (+ W15m via the slice copy) | D14b (cut 64 KiB) T-B x4
 H13c T-A prior/current x6 + Compare door [prior], [current] | H12e W16b "21 x 952,381" + T-A larger x3
 S6c w1[UTF-8 …] + w2 + w4 (w4 env, checked below) | X7 x1 "a row number repeated past 1,000" + "a row with no r= … again".
A-1 + memory (probes2/bench2.py: TB module by path vs T module, min of 3 interleaved, 14 families; T's scan tracemalloc peak per
cell; resume/bench313.txt, bench310.txt):
 3.13.18 WORST: 1 MiB TB 0.155 / T 0.138 s | 2 MiB 0.289 / 0.247 | 4 MiB 0.571 / 0.557 | 8 MiB 1.159 / 1.100; T scan peak 36,487 B at every size
 3.10.20 WORST: 1 MiB TB 0.170 / T 0.165 s | 2 MiB 0.340 / 0.333 | 4 MiB 0.694 / 0.658 | 8 MiB 1.369 / 1.357; T scan peak 46,905 B at every size
 Per family 8 MiB 3.13: escapes 0.35-0.50x TB; brackets/saw/quotes 0.95-0.98x; short strings 1.21x; "a\<nl> 1.36x;
 backslashes OUTSIDE strings 3.63x (0.065 -> 0.236 s) — slower per family, never the worst family; linear (x2 per doubling).
Patch: private GIT_INDEX_FILE `git add -A src tests; git diff --cached --binary f197e16` sha256 400a854e… == patches/R12-final2 ==
`git diff HEAD`; `git archive f197e16` + `git apply` the patch -> src/ and tests/ identical to T (diff -rq exit 0). 14 files, +1,799 / -65.
Why E5, not (B) or (E) — re-checked by me (probes2/alt_check.py; resume/alt_check.txt), the remedies AS WRITTEN vs TB at limit 2:
 '"a\<nl>[[[' TB True / B False / E False;  '\"[[["' TB False / B True / E True  -> both move a decision (TOO_DEEP vs "not JSON").
Battery (one file per pytest in T, module path printed: resume/battery/INDEX.txt): the 9 owed tests/web files 9 exit 0 (44 + 29 + 11
+ 25 + 17 + 64 + 10 + 17 + 18 = 235 passed); core 8 re-run by me exit 0 (68 + 79 + 30 + 28 + 38 + 18 + 420 + 197 = 878 passed).
With the earlier run's 109 logged files (battery/INDEX.txt, raw pytest logs, all written after T's last edit at 00:00:15Z): 118 of
118 files run; reds = test_lodestar_pyz 2 (byte-identical / allowlist: REBUILD NEEDED in T) + test_pdf_export 2 (this image's
pdfdetach). ARCH (rebuilt archive copy): test_lodestar_py310 23 passed; test_lodestar_pyz 36 passed.
S6c in full (resume/s6c_full.txt): w1[UTF-8 declared xUTF-8], w2, w4 red; w4 red on a copy where the encoding module is unmutated
(resume/w4_unmutated_copy.txt: 1 failed) — environment (a copy has no 00_REFERENCE_INTAKE), not S6c's.
mypy 2.3.1 AND 2.5.0 (cache outside T): "Success: no issues found in 195 source files". T at end: diff sha 400a854e…, 14 status lines.
