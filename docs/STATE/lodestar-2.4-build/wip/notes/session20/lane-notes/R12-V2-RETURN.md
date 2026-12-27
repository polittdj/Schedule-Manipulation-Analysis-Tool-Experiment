# R12-V2 RETURN — the NUMBERS second verifier (FABLE) of lane R's R1 + R2, on the FINAL tree — 2026-12-17 22:16-23:31Z
status: 0 PRODUCT in R1 + R2; 5 TEETH (T-A the one that matters), 3 TEXT, notes.   lead_ruling_needed: (empty)
MY READING of ADR-0564 for the empty field: T-A..T-E are tests-only witnesses (about 30 lines in two test files) for the stage E costed backlog; none is
a LAW 1 / LAW 2 / parity-number guard survivor. If the lead reads R-110 H1's bound as such a guard, T-A is the one that would reopen the stage.
notes: /tmp/claude-0/s/633146967856/scratchpad/build/notes/R12-V2.md   runs: $B/runs/R12-V2/   probes + mutant catalogue: $B/scratch/R12-V2/{probes,bin}/
copies: $B/mut/R12-V2/{P0 (f197e16 src), G (T + rebuilt archive), GA, mb, PRE3 (xlsx_read before R12-FIX3), OLDT (f197e16's tests)}
T = $B/wt/R12 UNTOUCHED: HEAD f197e16, `git diff HEAD` sha256 992d409e2ee8… at start and end (== $B/patches/R12-final-on-f197e16.patch), 14 status
lines, LODESTAR.pyz cd95d89d… (f197e16's: REBUILD NEEDED at carry-in). Blind until my plan was on disk (notes section 1); then the RETURNs were read.
R12-FIX3 had no re-verifier: this campaign is its verification too.

## WHAT HOLDS (each line measured by me; printed lines in the notes)
1. DIFF SCOPE: an AST unit diff f197e16 -> T names only DESIGN-R-v2 section 9's R1 + R2 units, R-185's (xlsx_read `_row_number`, `_ref_column`,
   `_col_index`, `_parse_xml`), R12-RV2 X1's `_which_row`, and intake.py's module docstring. No R3 / R4 unit.
2. WITNESSES red -> green, 3.13 (T's tests; src f197e16 -> src T): encoding 14 failed -> 24 passed; test_schedule_read 5 failed -> 420 passed; intake
   2 -> 38 passed; bounds 23 -> 27 passed; xlsx_read_numbered 18 -> 77 passed; restore_api 11 -> 28 passed. 3.10 through the archive: T's py310 tests
   on f197e16's archive "6 failed, 17 passed" (W10, W12, W11 x2, W14 x2 by name) -> on the archive rebuilt in a copy "23 passed"; pyz "36 passed".
3. OWN MUTANTS: 98 in-process (79 red by name) + 13 at the archive (10 red by name). Every survivor is listed below: 5 TEETH, the rest shown
   equivalent or dismissed with the printed reason. R12-FIX3's pins hold under my own mutator (row 0, each separator, 0-is-0, the literal, every echo).
4. LINEAR: 18 own families at 1 / 2 / 4 / 8 MiB on 3.13.18 and 3.10.20: worst 8 MiB 1.33 s / 1.49 s, no super-linear family. Doors at their caps:
   8 MiB record 1.59 s; over the cap 0.09 s; PDF attachment 8 MiB 1.51 s; studio call 60 KB 0.00 s. The export below the budget is linear (2.0 / 4.0 /
   8.0 M cells: 2.5 / 5.1 / 10.4 s, 392 / 721 / 1,374 MB) -> ~26 s, ~3.3 GB at 20 M (not run at the budget).
5. LAW 1: 80 sentinel placements through the real doors: T 1 echo (pre-existing, outside the diff: N-1), 0 statuses >= 500, stderr 0 bytes, logging
   0 bytes, session untouched; f197e16 41 (the sweep sees an echo). Every new sentence is fixed words; `what` is a checked slot name.
6. CENSUS: every tracked non-source file (282 forms) through intake.take (live Java), read_xlsx, read_xlsx_numbered x3, read_pptx, read_pdf_payload:
   922 lines, f197e16 vs T `diff` 0 lines; 72 schedules READ (29 .mpp + 43 XML) with equal digests; 98 workbooks READ in every reader setting.
7. MOVED PINS: 8 vs f197e16 (2 intake, 5 schedule_read, 1 xlsx) + R12-FIX3's 6 word pins — each kept as a comment with its ruling, each OLD form red
   on T (f197e16's own test files against T's src) and each NEW form red on f197e16. No assert lost (per-file counts never fall: 47->47, 25->45, 51->79, 0->17, 309->315, 0->34, 22->38), no new skip / xfail.
8. GATE in T (no caches): ruff check "All checks passed!"; format "2505 files already formatted"; mypy 2.3.1 AND 2.5.0 "Success: no issues found in
   195 source files" (2.5.0 was UNVERIFIED until now); bandit exit 0; node --check exit 0. Population battery (94 non-browser files naming a changed module / function or the door helpers, one file per pytest in T): 88 run, 84 exit 0, 4,701 passed, 9 xfailed; reds = test_lodestar_py310 6 + test_lodestar_pyz 2 (REBUILD NEEDED: C-1) and test_pdf_export 2 (this image's pdfdetach: the same 2 with src f197e16); test_onepager_deck.py was CUT by my 280 s cap (no F seen: no result); 6 render-family files NOT RUN.
NUMBERS (independent oracles): the scan vs MY character state machine, the generator's own depth and json.loads + object depth on 24,012 valid texts
written by my own serializer: 0 / 0 / 1 disagreements (the 1 = an object with a repeated key: the parser keeps the last value; the text does nest 65
deep); 4,000 damaged deep texts: 0 where the scan says "not deep" and a parser recursed; 1,500 row sets vs the rule typed from the design: 0; 3,000
workbook row sequences vs my ECMA-376 oracle: 0; 368 MSPDI byte forms: READ only UTF-8 bytes declaring UTF-8 or nothing, never U+FFFD. ONE output
digest (35c922447f4b…) on 3.10.20 == 3.11.18 == 3.12.3 == 3.13.18 from the rebuilt archive; 22 door answers through the archive as a program
3.13 == 3.10. Every figure in the diff's comments recomputed and right (products, 2**20, 2**14 = XFD, "3.4 s" re-measured 3.47 s, depth 7 of a real
record, 9,998 / 9,997). The grid formula equals what `_rows_table` builds (300 ragged sets). R12-FIX3 changed WORDS ONLY (3,000 workbooks:
"decisions moved 0"). The program's own export cannot fail its own bound (the list door keeps 5 columns; the workbook carrier 13).
The .mpp door hands the reader UTF-8 with the JVM forced to windows-1252 (29 of 29 READ; 70 non-ASCII characters, strict decode).

## FINDINGS
T-A TEETH — the Compare slots' rows have NO witness. Mutant H13c (`_check_rows` only for slot "list") passes the 291-test record set, and no test in
   the repository asserts a "prior rows" / "current rows" sentence (grep empty). T is right ("the record's prior rows are numbered outside a sheet's
   rows", session untouched; 9 of 9 slot x refusal cases refused); under the mutant a Compare deck whose prior row is numbered 10**400 "Restored the
   Compare slide …" and "workbook export -> NO ANSWER in 12.4 s" — R-110 H1 itself, with nothing red. Fix (tests only): W16 / W16b over
   `("list", "prior", "current")`, and one W15 through the Compare restore door. Probe probes/h13c_door.py.
T-B TEETH (low) — nothing shows the scan reads the WHOLE text. D14 / D14b (`finditer(text[:1 MiB])` / `[:65536]`) pass the in-process set and the
   archive tests ("23 passed"). Under D14b a 1,100-deep value after 100 KB: 3.13.18 "PARSED", 3.10.20 "the record is not JSON" — R-110 D1 back. T:
   the deep sentence on both. Q14 (BACKLOG) is exactly a future change to the scan's cost. Fix: one W13 case (65 deep after 100 KB -> TOO_DEEP).
T-C TEETH (low) — E-08's equality is sampled only by names that do not END in "utf-8": S6c (`not encoding.upper().endswith("UTF-8")`) passes 62 tests
   (the 606-name population has none). T refuses "xUTF-8", "UTF-8x", "UTF-80", "UTF.8" (my corpus). No letter can garble either way (the decode is
   strict): a policy witness. Fix: three ids in DECLARED_OTHER.
T-D TEETH (very low) — the budget's edge is pinned 20 cells wide: H12e (MAX_PADDED_CELLS = 20,000,001) passes; 21 x 952,381 = 20,000,001 separates.
T-E TEETH (pre-existing check, low) — a REPEATED row number: X7 (`number <= previous` -> `<`) passes 27 of the 29 files naming the reader ("868 passed,
   9 xfailed", module path = the mutant's): the only out-of-order witnesses run BACKWARDS. T refuses ("rows out of order: row 7 follows row 7").
X-1 TEXT — DESIGN-R-v2 section 6: "16,379 x 1,220 = 19,983,380 cells" is 19,982,380 (not in the tree: keep it out of the ADR).
X-2 TEXT (low) — intake.py's new docstring: "an all-ASCII file of this kind the reader alone would still read" holds when the file declares UTF-8 or
   nothing; a UTF-16 file that DECLARES UTF-16 is refused by the reader alone (OTHER_ENCODING). The intake refuses all of them first.
X-3 TEXT (low) — MAX_JSON_DEPTH's comment and the bounds docstring: "993 on 3.11 and 994 on 3.10": here 994 on both at a script's top level, 972 from
   20 frames deeper (R12-RV1 N1 said so; "about 1,000" is true). 9,998 / 9,997 reproduce exactly.
N-1 NOTE (pre-existing, outside the diff; R-185's rule) — session_payload.py:502 echoes 20 characters of a record KEY: "Nothing restored from
   export.pptx: the record's list slot 'ZZSENTINELZZSENTINEL' is not one." Same on f197e16. Stage E backlog candidate.
N-2 NOTE (pre-existing, known: A0923-IMP-005 strict xfail; R12-FIX3's note CONFIRMED) — a workbook row r="²" or r= of 4,301+ digits answers
   "500 LODESTAR hit an unexpected error." at THREE doors (restore, list upload, risks upload), 3.13 == 3.10, no echo, session untouched. New for
   the record: ADR-0423's remedy (isdecimal) does not close the digit-count shape ("9" * 4301 is decimal; int() raises). R-184 N8's "both refuse" is
   a 500. Also read, not refused: r="٣" / r="３" as row 3.
N-3 NOTE — dismissed survivors: S8 `decode("utf-8")` (no decision moves at the door; expat's column number differs by one in 5 refusals; a doubled
   mark is refused by the sniff either way); X9 (equivalent: no accepted row is past the last); X10 (the safe direction); D11a and H11 (equivalent).
N-4 NOTE — witnesses that live ONLY in test_lodestar_py310.py: the depth check at the PowerPoint alt text, the studio call and the PDF attachment
   (D2, D3, D4, D16, D17, D18 survive the in-process files; each is RED BY NAME there on both interpreters). CI's `lodestar-py310` job holds them.
N-5 NOTE (outside the diff, seen in passing) — one Compare record names its files in another ORDER by carrier ("…from April.xlsx and March.xlsx"
   from a deck or a PDF, "…from March.xlsx and April.xlsx" from a workbook); a record whose rows repeat a number or run backwards restores from a deck
   where the workbook reader refuses "rows out of order".
C-1 CI — REBUILD NEEDED: in T test_lodestar_py310.py "6 failed, 17 passed" and test_lodestar_pyz.py "2 failed, 34 passed" (byte-identical /
   allowlist) until the lead rebuilds the archive; on the rebuilt copy 23 / 36 passed.

## UNVERIFIED (what would settle each)
- test_onepager_deck.py (cut by my cap) and deck_layout / deck_render / fill_and_fit / painters / painters_render / summary_fit (not run): render files
  that name the door helpers only.
- The browser batteries and the whole suite (not run by me: a shared box; R12-B's 29 browser files are testimony on its tree; the later loops moved
  only xlsx_read's words, which no browser test quotes — grep). The stage join / CI settles it.
- Windows and macOS; a real Windows JVM for the .mpp door (emulated here by forcing the JVM's charsets on Linux).
- The workbook export AT the 20,000,000-cell budget (extrapolated from 2 / 4 / 8 M cells; the design's 22.7 s / ~3 GB agrees).
- 3.10.0-3.10.6 (no int-digit limit) — not installed.
- R12-B.md / R12-V1.md / R12-RV1.md / R12-FIX1.md / R12-FIX2.md / R12-RV2.md were not read
  whole (their RETURNs were): I verified the tree, not their notes.
- Ignored `__pycache__` files exist under T/src (some of my early probes ran without PYTHONDONTWRITEBYTECODE; git status is unchanged, 14 lines).
For memory (the main session decides): nothing new about the user. No memory note was used.
