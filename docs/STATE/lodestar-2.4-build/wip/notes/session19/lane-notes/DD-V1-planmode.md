# DD-V1 (first verifier of DD, LODESTAR 2.5 build) — what is done, and what remains once edits are allowed again

Plan mode became active at about 17:49Z (2026-12-17), while the verification was in its last stretch. From that point I
made no edit and started no new run. This file is the only one written after that point.

## Context

Task: DD-V1, STEP 2 of `/tmp/claude-0/s/288750596897/scratchpad/build/lanes/DD-BUILD.md` — verify the DD build
(tree `$B/wt/DD`, f197e16 + the builder's uncommitted diff) against DESIGN-DD-v3 + R-178 + R-180. Edit nothing tracked,
commit nothing, push nothing. Deliverables: notes `$B/notes/DD-V1.md`, the RETURN file `$B/notes/DD-V1-RETURN.md`, and the
structured return.

`$B = /tmp/claude-0/s/288750596897/scratchpad/build`, `$S = $B/scratch/DD-V1`.

## Done before plan mode (all on disk)

- Notes: `$B/notes/DD-V1.md` (sections 0-8, with every printed line).
- Probes: `$S/probe/` (v1probe.py, oracle_dd.py, pyz_drive.py, mutants.py, p2-p8, the chain scripts).
- Logs: `$S/runs/` (CHAIN1.txt is the one-line-per-run summary; NONEQUIV.txt; census_*.out; oracle_BUILD.out).
- Findings text, drafted: `$S/runs/FINDINGS.md` (two placeholders left: `__T6MORE__`, `__CAPTION__`).
- RETURN file, DRAFT ONLY: `$B/notes/DD-V1-RETURN.md` — it still holds the placeholders `__END__`, `__W310__`,
  `__GATE__`, `__FINDINGS__`, `__UNVERIFIED__`. It is NOT the finished return; the structured return is.

Result so far: 0 PRODUCT; the NUMBERS line holds (census re-run on the build and on pristine; independent ElementTree
oracle 72 of 72); 8 TEETH (DDV1-T1 … T8), 2 TEXT, 5 NOTES.

## In flight when plan mode began (started earlier; they write only under `$S/runs/`)

1. chain3: `lodestar_BUILD` (the whole `tests/lodestar` directory, non-browser, on the build copy), then
   `studio_browser_BUILD`, `caption_BUILD`, `caption_PRIS`.
2. chain4: the witness module itself under Python 3.10 against the rebuilt archive (`wit_PYZ_310.log`).
3. chain2c: mutants V40 (launch tile basis) and V41 (W1u's "CURRENT schedule's" / "this schedule's").

I read their results read-only (tail / cat) and report them in the structured return. I start nothing new.

## Remaining steps (to run only when execution is allowed)

1. Finish `$B/notes/DD-V1-RETURN.md`: replace the five placeholders with
   - the end time (`date -u`),
   - the 3.10 witness line from `$S/runs/wit_PYZ_310.log`,
   - the gate lines from `$S/runs/CHAIN1.txt` (lodestar_BUILD, studio_browser_BUILD, caption_BUILD, caption_PRIS),
   - the text of `$S/runs/FINDINGS.md` (after filling `__T6MORE__` from V40 / V41 and `__CAPTION__` from the two caption runs),
   - the UNVERIFIED list (below).
2. Append to `$B/notes/DD-V1.md` a section 9 with the same last results and the close time.
3. Nothing else: no tracked file is touched, nothing is committed or pushed.

## UNVERIFIED list for the RETURN file

- The full suite was not run. Run by me: the witness module, the four pin files, nine POLARIS² guard files, seven record
  files, the `tests/lodestar` non-browser directory, one LODESTAR browser file, the caption browser file, the archive's
  two files. The builder's other grep-listed files were not re-run by me; CI is the judge.
- Mutants V3 and V2b were not run (dropped under machine load; expected unreachable / equivalent).
- A status stamp at 00:00 (no instance in the 72 files); the operator's own file (not in this container).
- For an .mpp the oracle is the vendored converter's MSPDI (no second .mpp reader exists here).
- Which process made the refused calls to www.google.com (other lanes' Chromium was running; my lane ran no browser then).

## Verification of this plan's own steps

- After step 1: `grep -c "__" $B/notes/DD-V1-RETURN.md` must print 0.
- `git -C $B/wt/DD status --short | wc -l` must still print 18 and `git -C $B/wt/DD diff f197e16 | sha256sum` must still
  print d8697b3c… (the verifier changed nothing in the tree).
