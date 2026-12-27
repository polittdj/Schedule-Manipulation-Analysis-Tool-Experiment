# R12-V2 RETURN — the NUMBERS second verifier (Fable) of lane R, R1 + R2, final tree — 2026-12-17 21:59-23:04Z
status: FINDINGS (1 PRODUCT candidate, created by the fix; 2 TEETH, minor; 2 TEXT; notes)
lead_ruling_needed: F-MEM (PRODUCT: build a memory-flat scan, or accept and disclose); TEETH-1, TEETH-2 (minor: backlog or fix)
notes: /tmp/claude-0/s/288750596897/scratchpad/build/notes/R12-V2.md   scratch: $B/scratch/R12-V2 (pre = f197e16, Tc = T's copy with
the archive rebuilt, red = pristine src + T's tests, probes/, logs/, mut/)
T untouched: `git diff | sha256sum` b4380d8d7b3b10e9 at start and end, 14 status lines, LODESTAR.pyz == f197e16's (REBUILD NEEDED).
Blind until my campaign (1)-(8) was written (22:31Z); then R12-V1 (+RETURN), RV1-RETURN, RV2, FIX3-RETURN read and reconciled.

## WHAT HOLDS (each a printed line in the notes)
1. Diff read whole (2,016 lines): 7 src + 7 test files; every hunk in a function §9 or R-184 / R-185 / R-187 names; no R3 / R4 hunk.
2. Witnesses: GREEN on T's copy 653 passed (7 files; py310's 23 on the rebuilt archive, 3.10.20 + 3.13.18); RED on pristine src
   14 + 23 + 33 + 12 + 2 + 5 + 6 failed, by the names expected. In-process under 3.10 (bounds + xlsx_read_numbered): T 118 passed
   (+ N4: no uvicorn on this bare 3.10), pristine 56 failed.
3. My own doors (archive as a program): E-08 21 cases, R2 58 cases — pre RED as designed (13 garbled forms "Read … 6 tasks";
   record 1,100 deep restored; /api/title 30,000 deep and PDF 200,000 deep HTTP 500; row 10**400 restored, then the server
   OOM-killed), T refused by name; T on 3.10.20 == 3.11.18 == 3.12.3 == 3.13.18 on all 79 cases; no refusal touched the session.
4. Mutants, my own mutator: 56 in-process, 52 RED BY NAME; 6 archive-level (the archive rebuilt per mutant), 6 RED BY NAME
   (incl. the check moved AFTER the parser: only py310's W10 holds the order). 4 survivors: 2 equivalent (the byte-order mark;
   the floor of five, by arithmetic), 2 stand (TEETH-1, TEETH-2).
5. A-1: time linear on 12 shapes at 1 -> 8 MiB, 3.13 ratios 7.3-9.5 (worst 1.51 s), 3.10 ratios 7.2-9.0 (worst 1.71 s).
6. Census: 758 inputs (every tracked fixture / intake file, gzip opened, 29 live .mpp conversions) through intake.take: pre == T,
   0 differ; READ 72, each schedule's WHOLE object digest equal; non-.mpp also T 3.10 == 3.13. Workbooks: 150 tracked zips x 4
   reader calls: pre == T == T on 3.10; 98 read to the same cells and row numbers, none newly refused.
7. Pins: the only removed test lines are the moved pins, each kept beside its replacement with the ruling named; assert counts
   only rise; test ids lost = the five renamed in test_schedule_read.py.
8. Gate: ruff check / ruff format --check (2505) / mypy 2.3.1 AND 2.5.0 (195 files) / bandit / node --check: all exit 0, on T.
   Tests: 98 unique files one per pytest (the 7 slow layout / render files included): 97 exit 0 (5,195 passed, 9 xfailed);
   test_pdf_export 2 pdfdetach reds = the same 2 on pristine.
LAW 1: every sentence the lane added or changed is fixed words; 24 door runs wrote stdout / stderr only, 0 sentinel hits,
stderr 0 bytes on 3.10 / 3.13 (on the distro's 3.11 / 3.12: 297 bytes of its own site error, not LODESTAR's).

## FINDINGS
F-MEM  PRODUCT candidate (created by D1 / D2's scan; the memory twin of A-1) — `session_payload._JSON_TOKEN`'s string token
  `"[^"\\]*(?:\\.[^"\\]*)*"?` keeps one repeat frame per ESCAPE in a string: +60 MB per MiB of `\"` or `\\` pairs on 3.13, +76 on
  3.10, freed at the match's end. Through the real restore door (probes/mem_door.py, a VALID JSON string, peak RSS of the server):
  a 17 KB .pptx (7.9 MiB record) T 538 MB / pre 67 MB; a 31 KB .pdf (31.9 MiB attachment) T 2,065 MB (3.10: 2,574 MB) / pre 137 MB
  (116 MB); a 40 KB .pptx (30 MiB alt text) T 1,984 MB / pre 162 MB; the same sentence on both trees. With the process held to
  1,500 MB (RLIMIT_AS) the PDF answers T "500 LODESTAR hit an unexpected error." where pre says "200 Nothing restored from
  big.pdf: the record is larger than any slide's." Bounded by the caps (worst ≈ 3.9 GB for a 60 MiB alt text: EXTRAPOLATED, not
  run), transient, session kept. Not weighed by §5 / Q14 / R-184 N2 (time only). COSTED REMEDY, not applied (probes/a1_alt.py):
  (B) a two-state scan over `\\.|["\[\]{}]`, or (E) strip `\\` then `\"` with str.replace and use `"[^"]*"?|[\[\]{}]` — each
  verdict-equal to T's scan on 4,000 random valid documents, peak +0 MB, 8 MiB in 0.04-1.6 s. A src change in session_payload.py
  (Opus fix + re-verify; V1's damaged-text check re-run on it).
TEETH-1 (minor) — MAX_PADDED_CELLS = 20_000_001 passes every test: no witness holds a grid in 20,000,001 .. 20,000,019. Separating
  input: [[1, ["a"]*21], [952381, ["b"]]] (21 x 952,381 = 20,000,001): T "…make a larger sheet than LODESTAR reads", mutant reads.
TEETH-2 (minor, a pre-existing line this lane re-formatted) — `number <= previous` -> `<` in xlsx_read._row_number passes every
  test: no witness repeats a row number. T: `<row r="5">…<row r="5">` -> "rows out of order: row 5 follows row 5"; mutant reads both.
TEXT-1 — lodestar/intake.py's module docstring: "an all-ASCII file of this kind the reader alone would still read, its names
  right" is true only when that UTF-16 file declares UTF-8 or nothing; declaring `encoding="UTF-16"` it is REFUSED by the reader
  alone ("The file declares a text encoding other than UTF-8…", LE and BE; probes/text_truth.py).
TEXT-2 (minor) — schedule_read.py's module docstring cites ``web/app.py:8046`` for the product's decode; that line is
  `if line not in lines:`; the decode is at web/app.py:8067 (same on f197e16; the sentence was rewritten by this lane).
NOTE-ECHO (pre-existing sibling of R-185 N3, not in xlsx_read) — a record whose list slot is named "ZZSENTINELQ-slot-name…" ->
  "Nothing restored from s.pptx: the record's list slot 'ZZSENTINELQ-slot-nam' is not one." (20 characters of the record's own
  text in the toast; session_payload.py:502; every JSON carrier).
NOTE-500 (pre-existing; IMP-005's mechanism, wider than its xfail's case) — the Excel carrier: `<row r="999…9">` of 5,000 digits,
  like r="²", -> "500 LODESTAR hit an unexpected error." at T's door on 3.10 and 3.13 (session untouched, stderr empty); the reader
  alone raises the same bare ValueError on pristine (probes/pre500.py, 3.13 and 3.10) — the pristine DOOR was not re-run.
NOTE-EXPAT (pre-existing, outside the diff) — a schedule declaring `version="2.0"` is READ on 3.10.20 (expat 2.8.1) and refused
  "not well-formed XML (XML declaration not well-formed…)" on 3.13.18 (expat 2.9.0): one input, two answers by the
  interpreter's expat; MS Project writes 1.0 (1.1 reads on both).
NOTE-ADR — loop 2 changed TWO sentences POLARIS's `read_xlsx` shares: `_col_index`'s and `_parse_xml`'s codec sentence
  (shift_jis: "multi-byte encodings are not supported" -> "…declares an encoding this reader cannot use"); FIX3 names one.
NOTE-RED — W13 x4, W15a x3 and N4 go red on pristine by AttributeError / ImportError (the names are new), not by behaviour;
  their teeth are the mutants (D5-D10, D7, RESTORE_COLUMNS), all red by name.
NOTE-DEPTH — the 3.10 / 3.11 parser depth measured here is 995 / 995 (the comment's 994 / 993 are R12-V1's; ±2 by stack depth).
NOTE-CI — no test CI runs holds an E-08 REFUSAL on 3.10 (py310's schedule run reads UTF-8 only); held here by the door probe.

## UNVERIFIED by me
13 browser files of the population (list in the notes); tests/installer; the whole suite in
one process; Windows / macOS; F-MEM's 60 MiB alt-text worst case (extrapolated); F-MEM on a machine that overcommits and kills.
## For memory (the main session decides): nothing new about the user or the project's standing rules. No memory note was used.
