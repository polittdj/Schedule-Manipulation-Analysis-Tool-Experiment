# CONV-B RETURN (lane CONV builder, Opus 5.5, 2026-12-11 ~16:57Z). STATUS: DONE. Notes: notes/CONV-B.md

BUILT in wt/CONV (uncommitted): D1 `_PIN` (25 sha256 literals, PIN_DIGEST 6daad6a1…), D2 `_find_converter` (today's checks
first and they still stop the search; then identity: a pin that differs is REFUSED, an unpinned one is PASSED OVER and named;
fix sentence), D3 `Capability.fingerprint` (compare=False), `Converter`, `convert_named`, `Schedule.converted_by` (page-only;
compare/repr False), D4 the file card / Compare slot line, one console line per conversion, one at start (`__main__.main`).

QC-3: P1' 29/29 tracked .mpp are MPP14 (older formats: no file, limit stands); P3' -verbose:class: every file-loaded class is
under classes/ or lib/*.jar — SURVIVED; P9' map clean (no asdict, repr, writer, record or doc.notes reaches the field;
OnePagerDoc unchanged) — no STOP.

RED FIRST: new tests/lodestar/test_lodestar_converter_pin.py, 22 cases: daee665 "20 failed, 2 passed" (T2: "a July-like
converter was run: done parts {6997: 0.736842, 5541: 0.767857, 5540: 0.767857, 5543: 0.892857}"); T "22 passed". 15 mutants
red by name (M1-M15), plus the lockstep's teeth shown (M9).

CENSUS: 29 conversions through the new bridge, all db634566…, TPD>0 29/29; "shaded 5340 stopped 166 withheld 4"; 71 files
3.10 (built archive) == 3.13; guard 3 vs daee665: 0 repr / 0 count differences; C' table: test_schedule_splits 243 passed,
0 skipped.

PINS MOVED BY NAME (test_lodestar_mpp_bridge.py): Capability field list (+fingerprint); the import set (+hashlib, +sys); the
banner test's silent console -> exactly the one converter line. Fixture move: FAKE_PIN in `machine` + setup lines (listed).

GATE: 34 test files green (lists in notes); test_lodestar_pyz 2 lockstep reds — REBUILD NEEDED. ruff, format, mypy, bandit clean.

UNVERIFIED: Windows (normcase simulated only), MPP8/9/12, the hash-to-load gap, the operator's file, five browser files.
