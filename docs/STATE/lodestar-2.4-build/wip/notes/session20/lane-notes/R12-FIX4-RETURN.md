# R12-FIX4 RETURN — F-MEM BUILT (R-190), T-A..T-E witnessed, X-2 / X-3 fixed — 2026-12-17 23:39Z .. 2026-12-18 01:08Z
status: DONE. 0 decisions moved, 0 sentences moved. lead_ruling_needed: (empty)
Two runs: the first R12-FIX4 (23:39Z-00:35Z) built the fix, the tests and the patch. The container restarted at about 00:40Z (the
battery was cut at 109 of 118 files). This second run (00:40Z-01:08Z) RE-MEASURED every load-bearing claim of the first run's notes
itself (QC-3, differential, mutants, A-1, memory, door, statics, mypy, archive tests, patch proof) and finished the battery.
notes: $B/notes/R12-FIX4.md (first run, then "RESUME"). runs: $B/runs/R12-FIX4/ (first run) and $B/runs/R12-FIX4/resume/ (this run).
probes: $B/scratch/R12-FIX4/probes/ (first run, the ones used here were read whole) + probes2/ (mine: mem2, diff2, bench2, mutate2, alt_check).
T = $B/wt/R12, HEAD f197e16, uncommitted. `git diff HEAD | sha256sum` 400a854e41fe… == $B/patches/R12-final2-on-f197e16.patch.
TB = f197e16 + R12-final patch (T before this fix; re-proved: diff -rq empty). P0 = f197e16 pristine.

## QC-3 FIRST: F-MEM REPRODUCED (before any edit by the first run; re-measured on TB by me)
In-process, json_too_deep on a VALID JSON text {"lodestar":{"x":"<escape pairs>"}} (probes2/mem2.py, module from <tree>/src, path asserted):
| interpreter | TB 1 MiB RSS | TB 2 MiB RSS | TB tracemalloc 1 MiB | T 1 / 2 MiB RSS | T tracemalloc 1 MiB |
| 3.13.18 | +59.9 MiB | +122.4 MiB | 79,365,740 B | +0.0 / +0.0 | 36,487 B |
| 3.10.20 | +75.7 MiB | +153.5 MiB | 100,191,772 B | +0.0 / +0.0 | 46,905 B |
(`\\` and `\"` pairs give the same figures.) Through the REAL restore door (LodestarServer over HTTP, peak RSS over base, 3.13.18):
| carrier | TB | P0 (f197e16) | T (fixed) | answer, identical on all three |
| .pptx 18 KB, record 7.9 MiB | +508 MiB | +34 MiB | +34 MiB | 200 "Restored the Timeline slide from Program list.xlsx: 4 item(s). …" |
| .pdf 32 KB, attachment 31.9 MiB | +2,010 MiB | +79 MiB | +79 MiB | 200 "Nothing restored from big.pdf: the record is larger than any slide's." |
First run, same door as a PROGRAM (the archive rebuilt in copies), pdf: 3.10.20 fixed +80 / TB +2,540 / f197e16 +79 MiB; 3.13.18 +80 / +2,030 / +80
(testimony from runs/R12-FIX4/arch_door.txt; not re-run by me — the in-process door above is).

## (1) THE FIX — reports/session_payload.py `json_too_deep` (choice E5)
T's own token kept, its escape repeat BOUNDED: `_ESCAPES_PER_MATCH = 256`; `_JSON_TOKEN` = `([\[{])|([\]}])|"[^"\\]*(?:\\.[^"\\]*){0,256}(?:(")|(?=\\.)())?`;
a match that stopped at the bound with an escape next (group 4) is taken on by `_JSON_STRING_REST` (up to 256 more escapes each) until the
string ends where one unbounded match ended it; brackets read by `match.lastindex` (no group() copy of a string). Signature unchanged.
WHY E5 (measured): the other verifier's (B) and (E) AS WRITTEN move decisions on damaged texts (alt_check.txt, limit 2:
'"a\<nl>[[[' TB True / B False / E False; '\"[[["' TB False / B True / E True — TOO_DEEP vs "not JSON"; first run: B 23,561 and E0 99,747
disagreements). Exact rewrites E1 / E2 / E3 were verdict-equal but ~1.5x T's worst time (first run, bench313_4mib.txt); E5 is exact,
flat, and its worst family is no slower than T's.
DIFFERENTIAL (T module vs TB module, 3.13.18 AND 3.10.20 — one answer on both):
- probes/diff_mod.py (read whole; re-run): 20,000 valid + 4,000 damaged + 6,046,617 exhaustive (length 0..8 over " \ [ ] newline a, at
  limits 0/1/2) + named edges; T AND T recompiled at K = 1, 2, 3: 0 disagreements each; parse_payload answers 24,014, 0 differ; digest 548ffc312cbedb56.
- probes2/diff2.py (mine, with an INDEPENDENT character-by-character oracle): strings of 0..1,500 escapes straddling 256 / 512 / 768,
  7 escape kinds (\\ \" \n \u0022 surrogate pair \/ \t) x 9 tails (closing quote, none, lone backslash at the end, \<newline>, \\<newline>,
  \", raw newline, brackets) around 63 / 64 / 65-deep values + 20,000 random valid docs + 20,000 damaged twins: 179,404 scan checks
  T!=TB 0, TB!=oracle 0 (both verdicts seen); parse_payload 44,851 answers T!=TB 0 (6 sentence kinds); digest b8d32649d9c53758 on both.
- Doors: the two carriers above, the same status and sentence on TB, P0 and T.
A-1 TIME (probes2/bench2.py, min of 3 interleaved, 14 families, WORST family per size):
| size | 3.13.18 TB / T | 3.10.20 TB / T |
| 1 MiB | 0.155 / 0.138 s | 0.170 / 0.165 s |
| 2 MiB | 0.289 / 0.247 s | 0.340 / 0.333 s |
| 4 MiB | 0.571 / 0.557 s | 0.694 / 0.658 s |
| 8 MiB | 1.159 / 1.100 s | 1.369 / 1.357 s |
Linear (x2 per doubling). Per family at 8 MiB (3.13): escape families 0.35-0.50x TB; brackets / saw / quotes 0.95-0.98x; short strings 1.21x;
"a\<newline> strings 1.36x; backslashes OUTSIDE any string 3.63x (0.065 -> 0.236 s) — slower in that family, never the worst family.
MEMORY of the scan (T, tracemalloc peak, every family, every size 1..8 MiB): max 36,487 B (3.13) / 46,905 B (3.10) — a constant, not a
cost over the text (no string copied); RSS over base +0.0 MiB at 1 and 2 MiB (above).
RED-FIRST WITNESS (tests/reports/test_session_payload_bounds.py, W15m): tracemalloc peak of one scan of a 1 MiB string of escapes < 256 KiB,
4 escape kinds — TB 79,365,740 B (u-escapes 26,709,216) FAILS, T 36,487 B passes (3.13 pytest); 3.10 (no pytest) the witness's body:
TB 100,191,772 B fail / T 46,905 B pass. Deterministic (bytes, not wall-clock). Plus ends-where tests at 255/256/257/511/512/513/1,000
escapes, a 600-text oracle test, and the bound pin.
MUTANTS (probes2/mutate2.py, a copy each, module path asserted; resume/mutants.txt) — 14 of 14 RED BY NAME:
OLD (TB's token restored) -> W15m x4 + pin; K1 repeat unbounded -> W15m x4; K2 group 4 ignored, K3 `while`->`if`, K9 lookahead `\\` not
`\\.`, M1 `lastindex == 1`, M2 `pos = match.end()` -> ends-where tests + the oracle test; M3 bound 100,000 -> W15m x4 + pin; and the TEETH below.

## (2) TEETH (tests only) — each red by name on its mutant (re-run by me)
T-A: bounds `test_t_a_every_list_slot_s_rows_are_held_to_a_sheet_by_the_slot_s_own_name` (list / prior / current x numbered-outside /
  wider / larger, beside a well-formed other slot, both orders) + restore_api `test_t_a_a_compare_deck_whose_record_numbers_a_slot_s_row_outside_a_sheet_is_refused`
  [prior], [current] (a real Compare deck, row 2 = 10**400: the exact toast, session untouched, /export/xlsx/onepager-compare 200).
  H13c RED: 6 in-process + the Compare door [prior], [current].
T-B: bounds `test_w13_the_scan_reads_the_whole_text_…` (65 deep after 100 KB / after 1 MiB, letters / escaped quotes). D14 RED x2 (after
  1 MiB) + W15m; D14b RED x4.
T-C: encoding DECLARED_OTHER += xUTF-8, UTF-8x, UTF-80, UTF.8. S6c RED: w1[UTF-8 declared xUTF-8], w2 (w4 also red, but it is red on
  any copy: no 00_REFERENCE_INTAKE there — shown on a copy whose encoding code is unmutated).
T-D: W16b "21 x 952,381" (20,000,001). H12e RED: W16b[21 x 952,381] + T-A larger x3.
T-E: xlsx_read_numbered X1 + "a row number repeated past 1,000" (7,000 follows 7,000) + "a row with no r= after a row, then that row's
  number again" (8 follows 8). X7 RED x2.
TEXT X-2 (intake.py docstring) — re-measured (x2.txt): all-ASCII UTF-16 LE/BE, no mark, declares UTF-8 / nothing / none: READ 16 tasks;
  declares UTF-16 / utf-16le: REFUSED "The file declares a text encoding other than UTF-8; …". The sentence now says exactly that.
TEXT X-3 (MAX_JSON_DEPTH comment + bounds docstring) — re-measured (depth.txt): 3.10.20 994 / 973; 3.11.18 994 / 973; 3.12.3 9,997 /
  9,997; 3.13.18 9,998 / 9,998 (top level / 20 frames deeper). The text: "9,998 on 3.13 and 9,997 on 3.12 wherever it is called; on 3.11
  and 3.10 … about 1,000 … 993 to 995 at a script's top level, 972 or 973 from 20 frames deeper" — covers this machine and both R12-V2s.
ANTI-WEAKENING: tests T vs TB = additions only (+32, +6, +178, +10 lines) except 3 lines of the bounds module DOCSTRING replaced (X-3's
  figures, the text this fix was asked to correct). No assert deleted or changed; no skip / xfail added.

## GATE (in T unless named)
ruff 0.16.9 check "All checks passed!"; format "2505 files already formatted"; bandit exit 0; mypy 2.3.1 AND 2.5.0 "Success: no issues
found in 195 source files" (cache outside T). Every test file naming session_payload / xlsx_read / intake / bounds: 118 files, one per
pytest, module path printed: 109 by the first run (raw logs, all written after T's last edit) + the 9 owed by me (235 passed) + 8 core
files re-run by me (878 passed). Totals: 116 exit 0; reds = test_lodestar_pyz 2 (byte-identical / allowlist: REBUILD NEEDED in T,
expected) and test_pdf_export 2 (this image's pdfdetach, red on pristine too). ARCH (a full copy, src + tests == T, archive rebuilt
1,964,859 B, `build_lodestar.py --check` current): test_lodestar_py310.py 23 passed (3.10.20 + 3.13.18), test_lodestar_pyz.py 36 passed.
PATCH: private GIT_INDEX_FILE, `git add -A src tests; git diff --cached --binary f197e16` sha256 400a854e… == patches/R12-final2-on-f197e16.patch
== `git diff HEAD`; `git archive f197e16` + `git apply` it -> src/ and tests/ identical to T (diff -rq exit 0). 14 files, +1,799 / -65.

## FINDINGS
NOTE-1 (cost, not a defect) — backslashes OUTSIDE any string scan 3.6x slower than TB per byte (8 MiB 0.236 s vs 0.065 s): the grouped
  alternation loses re's first-character skip. Never the worst family (bracket pairs 1.10 s). First run: a leading (?=["[\]{}]) restores it
  but costs bracket-dense text — not taken.
NOTE-2 — `if rest is None: return False  # pragma: no cover` is unreachable (group 4 is a lookahead on `\\.`, so the rest matches at least
  one escape); kept as a guard.
NOTE-3 (TEXT, low) — X-3's "wherever it is called" for 3.12 / 3.13 rests on two call depths (top level and 20 frames deeper), not every depth.
NOTE-4 — the W15m docstring cites "probes/door_mem.py", a scratch probe not in the repository (its figures are in this RETURN).
UNVERIFIED: the first run's archive-as-a-program door figures (arch_door.txt) and its E1-E4 timing table were not re-run by me (my in-process
door and my A-1 table were); Windows / macOS; the whole suite in one process; the alt-text door's 60 MiB worst case (TB extrapolated ~3.9 GB
by the other R12-V2; T measured flat in-process). REBUILD NEEDED at carry-in (LODESTAR.pyz carries session_payload.py).
For memory (the main session decides): nothing new about the user. No memory note was used.
