# DD-FIX1 RETURN (Sonnet 5.5, session 20, lead A186) — 2026-12-17 21:35Z-22:15Z (`date -u`)
Brief: S19-ROUND2 "DD-FIX1". T = $B/wt/DD (f197e16 + DD build). Notes + the full table: $B/notes/DD-FIX1.md. Tests only.

STATUS: DONE for the TEETH; ONE TEXT needs a src word change (STOP, lead). No PRODUCT.
- Changed: tests/lodestar/test_lodestar_status_date.py only (+513/-2; the -2 = `_Srv.__init__` gets `clock=CLOCK`). src / docs / README
  untouched (worktree-vs-index diff 0 lines there). Anti-weakening: no assert deleted or changed.
- Module on T, 3.13: `60 passed in 187.01s` (40 old + 20 new). ruff check . clean; ruff format --check . 2504 files.
- V4 FIRST: 3 witnesses (pptx all slides' legend; pdf legend + red-line caption + header; the clock case) red BY NAME on V4:
  `assert (['2/7/25'] and {'2/7/25'} == {'3/10/25'}`; the xlsx is byte-identical under V4 (md5 1e1bcaa4... both): the workbook draws no data
  date — shown equivalent and pinned.
- Every DD-V1 survivor now red by name on its mutant: V4 V8 V19 V24 V2 V11 V12 V12b V16 V13 V10 V36, plus V3a/V3b, V2b-derived/-status/-schedule
  (predicate truth table). V40 / V41 (my readings): V40f, V40g and V41e SURVIVED the old 40 (`40 passed`), now red; the rest were already red in old tests.
  V2b-none and V4-on-xlsx shown EQUIVALENT with printed reasons.
- Unrun V3 / V2b: run.

FINDINGS
- TEXT E8 (reproduced; src words -> lead): Restored the Timeline slide from list.xlsx: 2 item(s). No data date was set in the export: each page
  draws its schedule's status date (this page: the computer's date), or the computer's date. Marking CUI applied to both pages.   [session_payload.py:1344-1347]
- NOTE: DD-V1's FINDINGS.md (its 2 TEXT + 5 NOTES) is LOST; only E8 recovered. Re-sweep done by me found no other false DD sentence in README /
  DESIGN-SYSTEM / studio JS.
- NOTE: the F4 census instrument census_dd.py is lost (not in dd/instr, session19/dd-instr, nor the DD patch): the "committed census" cannot be re-run.
- NOTE: the module's runtime 115s -> 187s (+72s); the new launch / swap tests drive real loads.
- NOTE (inherited, not mine): DD-B's RETURN says "all green except one" but DD-V1 measured two pdfdetach failures too (this image's wrapper), red on pristine.

UNVERIFIED: the module under Python 3.10 (not run; DD-V1's 3.10 run was against the rebuilt archive and its log is lost); the old-40 survival of
V4 V8 V19 V24 V2 V11 V12 V16 V10 V13 V12b V36 is DD-V1's printed `40 passed` (re-run here only for V40*/V41*); V1 not re-run; V40 / V41 definitions are
my reading of DD-V1's one-line names.
