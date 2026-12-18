# DD-RV1 RETURN (Opus 5.5, session 20, lead A186): re-verify DD-FIX1 + DD-FIX2 on T = $B/wt/DD. 00:04Z-00:38Z (`date -u`)
Notes: $B/notes/DD-RV1.md. Logs: $B/runs/DD-RV1/ (CHAIN.txt + one log per run). Mutants: $B/scratch/DD-RV1/mut.py -> $B/mut/DD-RV1/<name>/.
Nothing committed or pushed; T not edited (its `add -A` tree is a8d19f95... before and after every run); LODESTAR.pyz not rebuilt.

STATUS: HOLDS. 0 PRODUCT, 0 TEETH open, 1 TEXT (stage-E backlog), NOTES. No STOP.

## What the diff since the DD build is (measured)
- T's INDEX == f197e16 + session19/wip/DD-build-on-f197e16.patch (private index, apply --cached): tree 5570b27a... both.
- Worktree vs index = 2 files, no untracked file: session_payload.py (+1 comment, 2 string lines replaced) and
  test_lodestar_status_date.py (+564 / -7). The 7 removed lines: `_Srv.__init__`'s signature + its LodestarServer line (DD-FIX1;
  default clock unchanged) and 5 lines = 3 asserts RE-PINNED BY NAME (R-189 E8), old text kept as comments, each new pin the same
  check on the new words (L1 `in msg`, L2/L3 `endswith`). Old test functions 22 -> 41, none missing; asserts 98 -> 196; no
  skip/xfail added. ANTI-WEAKENING: HOLDS.

## Witnesses: green on T, red BY NAME on their mutants (fresh copies of the FINAL T, one change each)
- T, whole module (3.13): `62 passed in 188.65s`.
- V4: `3 failed, 1 passed` — both test_a_compare_export_draws_the_current_schedules_status_date[pptx|pdf] and ..._computers_date_when
  _the_current_has_no_status_date; evidence `assert (['2/7/25'] and {'2/7/25'} == {'3/10/25'}`; the 1 pass is the xlsx equivalence pin.
- V8 `2 failed` (…title_with_no_status_date…[timeline|compare]: `assert 'status' not in {...}`); V24 `1 failed`
  (`assert datetime.date(2025, 3, 10) is None`); V19 `1 failed` (`assert '2025-02-07' == '2025-03-10'`); V2 `2 failed`
  (`assert True is False` at status_unrecorded); V40f `1 failed` (the equal-date tile: `'Timeline 2025-02-07 · Compare 2025-02-07' in …`);
  V40g `1 failed` (PRIOR alone: `'2025-02-07 · file status date' in …`); V41e `1 failed`.
- E8 words (the DD build's words put back): `6 failed, 1 passed` — the E8 witness x2, L1 [pptx|pdf|xlsx], L2/L3; the pass is V10's negative.
- MY OWN mutants (whole module each): M_landed (this page's date from the other page) 6 failed; M_saidlanded (W8 only when the LANDED
  doc has a date) `1 failed, 61 passed` = ONLY DD-FIX2's new ...states_the_rule_then_this_pages_date[status date absent] (the old 60
  were blind: DD-FIX2's witness adds real teeth); M_nothis 6 failed; M_xlsxw (record's status row not written) 6 failed incl. the xlsx
  equivalence pin; M_xlsxr (not read back) 4 failed; M_typed (status before typed) 14 failed; M_rec_typed (record date under a typed
  date) 14 failed; V1 (basis `== today` -> `is not None`) `62 passed`: EQUIVALENT by reading the three callers (server._dates(page)
  for _studio / page routes / launch, the preview's _dd_data_date(copy, page, clock)): every `today` handed to data_date_basis is
  data_date() of the same page, so untyped + a status date => today == that date. Reading-based (the 62 cannot refute it).

## DD-FIX2 changed WORDS only (no decision moved)
- AST proof (scratch/DD-RV1/astdiff.py, index vs T session_payload.py): `AST equal with strings blanked: True`; 628 == 628 str
  constants, 2 differ (the W8 sentence's two literal parts); FormattedValue nodes equal (135). Teeth: M_saidlanded's file ->
  `blanked: False`. The two constants feed only `said` (the restore message). The new text == R-189's ruled words exactly.
- Sweep (*.py/*.js/*.html/*.md over src, lodestar, docs/*.md, tests): the W8 words occur only in session_payload.py and the witness module.
- 3.10: both files parse under 3.10.20; session_payload imports from T under 3.10 carrying the new words.

## The census instrument (R-180 F4 / R-189 (2))
- DETERMINISTIC: the committed census_dd.py.txt re-run on T with PYTHONHASHSEED=12345, a private TMPDIR, nice 10: stdout
  BYTE-IDENTICAL to DD-FIX2's census_dd-T.txt (TOTAL 72/72/67/67/0/10375/274/10375/274, K_moves the 2 Hard files, DIGEST 3b43c048...),
  284 s. (DD-FIX2's +4.5 y shim run and its CLOCK=today mutant cover the clock.)
- ORACLE: the geometry's oracle (pristine f197e16, status date typed) shares no DD seam code — independent of what it judges. Its
  status-date column is NOT independent (both trees use the product's reader); I checked it independently: ElementTree <StatusDate>
  vs the census's column: 43 of 43 XML agree (teeth: one tampered line -> `DISAGREE … census: 2026-01-17 … ET: 2026-01-16`);
  19 of 29 .mpp match their MSPDI twin's ET-verified value 19/19; 10 .mpp have no independent reader (UNVERIFIED).

## Final patch
- $B/patches/DD-final-on-f197e16.patch (116,166 B, sha256 28e1c4d5a83585fd…): private index, `read-tree HEAD; add -A;
  diff --cached --binary HEAD`; 18 files. PROOF: `add -A` tree a8d19f9500fe352f8caeee199c20db927c16c014 == `read-tree f197e16;
  apply --cached patch` tree a8d19f95…; the 18 files patched onto f197e16's blobs in a plain dir: 0 byte-different from T.
  Teeth: one word changed in a patch copy -> tree b502d7aa… (differs).

## FINDINGS
- TEXT (stage-E backlog): test_lodestar_status_date.py l.720-722, DD-FIX1's section header: "where a mutant is no change any door can
  show, the note says so with the printed reason (V1, V2b-none, V3 through the page doors)" — the module prints no reason for V1
  (`grep V1` hits only that line) or V2b-none (pinned `status_unrecorded(None) is False`, no reason text). V1's reason is above.
- NOTE: M_saidlanded is caught ONLY by DD-FIX2's new E8 witness (absent case): it is load-bearing, keep it.
- NOTE: 10 of 29 .mpp in the census have no independent status-date oracle (the MPXJ bridge is the only reader).
- NOTE (mine, cosmetic): chain.sh's `rc=` column is the date's exit code; the pytest tail line is the verdict.

## UNVERIFIED
- The witness module under Python 3.10 (no pytest on 3.10 here; parse + import only).
- V1's equivalence is by reading the callers (the suite cannot refute it).
- The sampled DD-FIX1 mutants' survival of the OLD 40 was not re-run by me (DD-FIX1 / DD-V1's printed `40 passed`); I re-ran the new
  witnesses only. Not sampled: V11, V12, V12b, V16, V13, V10, V36, V3a/b, V2b-*, V40a/c/e/h/i, V41a/f/g.
- Full suite / mypy not re-run (string-only src change; DD-FIX2 ran mypy 2.3.1 + 2.5.0, ruff, bandit); I ran ruff check + format on
  the 2 changed files: clean.
