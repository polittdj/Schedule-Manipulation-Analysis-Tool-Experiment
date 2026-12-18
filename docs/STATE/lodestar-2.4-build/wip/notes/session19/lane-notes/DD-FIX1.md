# DD-FIX1 — Sonnet, tests only (STOP on any src change). Session 19 round 2, lead A185 (R-187).
Started 2026-12-17 21:26Z (date -u). Brief S19-ROUND2.md read whole; DD-V1.md, DD-V1-RETURN.md (draft), DD-V1-planmode.md,
$S/runs/FINDINGS.md read whole. T = $B/wt/DD (f197e16 + DD build, 18 paths in `git status`); witness module
tests/lodestar/test_lodestar_status_date.py (666 lines, read whole). Scratch: $B/scratch/DD-FIX1 (copies/ runs/ probe/).
Mutant source: DD-V1's $S/probe/mutants.py (V* patterns), applied one change in a COPY, never in T.

## Plan / QC-3 (written before the first mutant run)
Assumptions attacked (each a falsifiable claim): (1) each DD-V1 survivor is a TEETH gap not a defect -> BUILD must be green with
the new test and the mutant red; if the new test is red on BASE the claim "BUILD does the right thing" falls (STOP). (2) xlsx
Compare export carries no drawn data date -> BASE vs V4 xlsx bytes identical (printed below). (3) V2b / V3 / V36 are not reachable
through real doors -> pinned as unit tests of the function's contract (documented in the test). (4) Fixture variants
(LTF_NONE, LTF_ALT, LTF2_ALT, LTF2_SAME) change exactly one tag (`_edit` asserts count == 1). (5) Anti-weakening: new tests
only ADD; six existing tests gained additive asserts (_typed_everywhere, preview, two UNRECORDED bracket asserts, compare-restore
param "title" + two status asserts, fixture key compare-title); no assert deleted/changed.
Files edited: tests/lodestar/test_lodestar_status_date.py ONLY (orig kept at $F/test_status_date.ORIG.py, sha 139f6646...).

## Results (21:30Z-21:44Z; logs $F/runs/)
- BASE (T's src + new tests, copy): `55 passed in 195.62s` (was 40; +15). PRISW (pristine f197e16 src + the new module): `51 failed, 4 passed`.
- Red-before-green per mutant (one change in a copy of BASE, the named new test(s) only; CHAIN.txt): 
  V4 2 failed (pptx, pdf: `assert {'9/1/26'} == {'3/10/25'}`) | V8 10 failed (every `_typed_everywhere` consumer: `assert 'status' not in <Title>`)
  V24 1 failed (compare restore [title]: `assert date(2025,3,10) is None`) | V19 1 failed (`'2025-02-07' == '2025-03-10'`)
  V2 2 failed (let-go test + status_unrecorded unit) | V2b 1 failed (unit) | V11 1 failed (W4 second form) | V12 2 failed (file + Excel W7c)
  V16 1 failed | V10 1 failed ("No data date was set in the export…" while TYPED) | V40 1 failed (W9e `2026-09-01 · computer date`)
  V41 4 failed (3 compare carriers + typed restore: the exact bracket) | V13 1 failed (alert shown for EQUAL dates) | V12b 1 failed
  V36 1 failed (`field.compare is True`) | V3 2 failed (the two extra spellings; 2 plain spellings pass).
  V36 additionally: field `compare=False` made the unit red by behaviour (`replace(doc, status_date=None) != doc`) too.
- xlsx on V4 shown EQUIVALENT: BASE vs mut_V4 Compare xlsx — `xlsx differ: []` (every zip member byte-identical; the pdf differs in
  stream s0, the pptx in ppt/slides/slide1.xml): the workbook draws no data date when none is typed, so no xlsx witness exists to write.
- V1 (basis `== today` -> `is not None`): EQUIVALENT (DD-V1: both callers hand data_date's own result back as `today`) — unchanged, not re-run.
- V3 / V2b (DD-V1's two unrun): RUN now, red by name (unit tests; no real door reaches either: page_of normalizes the page before every
  call, and a held schedule always carries a digest) — the tests say so in their docstrings.
- Anti-weakening: vs the build's module, 0 lines deleted except two edited lines of one existing test (param list gains "title";
  the dropped file name is `c.pptx` for it and still `c.{carrier}` for the three old cases) — LEAD NOTE; all other changes pure adds
  (`_Srv.api` / `.raw`, `_edit` + 4 variant files, `_pair_of`, 6 additive asserts in existing tests, 11 new tests).
- Statics on T: `ruff check .` All checks passed; `ruff format --check .` 2504 files already formatted; node --check every static js OK.
  `diff -rq` T/src vs DD-V1's BUILD/src: identical (no src edit by me). Only file edited: tests/lodestar/test_lodestar_status_date.py.
- TEXT (DDV1-X1, X2): both are SRC text (docstrings in reports/onepager.py :3464 and :4784; the W8 default words in
  reports/session_payload.py): NOT done — brief says STOP on any src change. Proposed words in the RETURN for the lead.
