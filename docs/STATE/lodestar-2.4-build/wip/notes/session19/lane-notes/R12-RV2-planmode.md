# R12-RV2 — re-verify of loop 2 (R12-FIX2) — state when plan mode began (17:47Z)

## Done (measured, recorded in /tmp/claude-0/s/288750596897/scratchpad/build/notes/R12-RV2.md)
1. Loop-2 diff read whole (PRE = R12-RV1's POST copy; 4 files: xlsx_read.py + 3 test files).
2. Witnesses: unit PRE 11 failed / T 70 passed; door PRE 5 failed / T 26 passed (3.13.18, module path printed).
3. Own mutants: 15 run, 14 red by name, 1 (F1-reorder) shown equivalent.
4. N3 sentinel through 3 real doors x 14 placements: PRE 10 placements echo; T 0 of 42.
5. 3.10 == 3.13 for the reader alone (PRE and T).
6. expat words: 14 shapes x 2 interpreters, no echo.
7. Anti-weakening: no assert lost; the one moved pin (match \$A\$1) kept as comment.

## Census (finished 17:51Z, read-only compare)
- 98 tracked workbooks (by bytes) x {read_xlsx, numbered, numbered 13, numbered 6 + booleans} + restore / list / risks doors:
  `diff census_pre.tsv census_post.tsv` EMPTY — identical in all 8 columns; 98 READ in each reader setting; none newly refused.
- T untouched: git diff sha 27501c39…, 14 status lines, HEAD f197e168 (17:51Z) — same as at 17:16Z.

## Not done because plan mode forbids non-read-only actions (to run once plan mode ends)
- Battery ($R/bin/battery.sh: 30 test files naming the reader, one pytest each).
- Gate statics in T (ruff check --no-cache, ruff format --check --no-cache, mypy --cache-dir=/dev/null, bandit).
- Independent F1 three-carrier probe ($R/probes/f1_three.py: make on PRE, take on T).
- Append the final sections to the notes file and write $B/notes/R12-RV2-RETURN.md.

## Findings so far
- TEXT: "follows row 0" (no row 0) for a too-large or 0 first r=; "follows row 1048576" without separators beside "(1,048,576)";
  r=0 called "cannot be read".
- NOTE: POLARIS SRA import (web/app.py read_xlsx) words change too (shared _col_index / _parse_xml) -> name in the ADR (R-178 Q8).
- NOTE: ADR-0552 l.171 quotes the old xlsx words ("unknown encoding: ...") — dated record; the lane's ADR should say they changed.
- NOTE: committed workbooks contain no LODESTAR export: the restore census is "no settings sheet" x98 (weak for F1);
  list + risks doors carry the reader census.
