# WP6 — RETURN (state documents + package version; LODESTAR 2.5.0 close-out, lead A186, session 20), 2026-12-18

Tree T = /tmp/claude-0/s/633146967856/scratchpad/build/wt/CLOSE (323e2c1 + the three verifiers' edits + mine). I edited ONLY:
docs/STATE/HANDOFF.md, docs/STATE/HANDOFF-ARCHIVE.md, docs/STATE/SESSION-LOG.md, docs/STATE/LESSONS-LEARNED.md,
docs/STATE/NEXT-SESSION-PROMPT.md, pyproject.toml (the version line only). Nothing committed, staged in T's index, or pushed;
/home/user/b738 only read. Scratch: build/mut/WP6/ (released archives, the patch's real apply), runs: build/runs/WP6/.

## What was written
1. **HANDOFF rotation** — the 2026-12-17 (v1.0.320) section moved VERBATIM to the top of HANDOFF-ARCHIVE.md ("# Handoff" ->
   "# (prior) Handoff"); proved by script: archive tail == the old archive byte for byte, the demoted section == the old
   section, the pointer section unchanged. New section 11,974 B (<= 64 KB), exactly one "# (prior)" heading. It carries:
   the next-session card (Opus 5.5 lead, effort high, START IN PLAN MODE, the four efficiency rules, ADR-0564's
   strongest-model exception for the numbers build); Highest ADR **ADR-0575**, Version **1.0.321**; LODESTAR 2.5.0 in ten
   lines; the carries and the floor (456 at 419c1e0, 485 with WP-3); the hand-over and the operator's test (R-202);
   the two known issues with workarounds; NOT done with pointers (the merge; ADR-0575 §7; the stage-E backlog; the
   POLARIS queue #748 / #750-#753 and the ADR numbers they claim; CP audit after "GO" — session19/CP-AUDIT/PLAN-APPROVED.md;
   NEXT-BUILD-REQUEST.md, 13 items + the seven answers + three builds; R-201's housekeeping; CONTRACT.md's fate unruled);
   questions 1-3 on defaults. Every CI / merge / installer sentence says "read it off the pull request".
2. **SESSION-LOG** — one appended entry "2026-12-17/18 … (ADR-0569 … ADR-0575; latest ADR-0575) · v1.0.321", with the
   close-out gate line measured below.
3. **LESSONS-LEARNED Part VIII** — 11 entries inserted above "2026-12-17 — Green on 2026-12-12 …", newest first: 2026-12-18
   test builds early (R-200 / R-202); a stopping rule (R-200 / R-201); a CPU-throttled browser cannot refute a server-side
   race (R-198 / R-199); the 3-hour per-carry CI given up (R-192 / R-195 / R-198); dry run vs run (R-193); a gate is an
   instrument (R-193); a ruled equivalence refuted (R-189 -> R-192); a depth-1 fetch graft (R-191); 2026-12-17 two leads one
   round (R-190); two blind Fable verifiers (R-190); the census instrument (R-180 F4 / R-189 / R-191). Each ends in a
   "The lesson." line saying what to do differently.
4. **NEXT-SESSION-PROMPT** — closing line "Highest ADR 0575. Version 1.0.321. Schema 2.17.0." (Schema re-read:
   `model/__init__.py:64` "2.17.0"); nothing else (ADR-0568's precedent; DOC-014 checks no other pointer in the file today).
5. **pyproject** `version = "1.0.320"` -> `"1.0.321"` (diff vs 419c1e0: that line only). `main` = 16368b22 reads 1.0.320 (ls-remote).

## Red first, then green (QC-1)
- Unedited T: `test_state_docs` 2 failed (HANDOFF / SESSION-LOG lack ADR-0575) + DOC-014 failed ("Highest ADR 0568") = 3.
  After the version bump alone: 4 (the top-section version pin red by name too). After the docs: state_docs + `_doc` +
  standing_rules **13 passed, 16 xfailed**.
- The 30 test files that read docs/STATE, docs/adr or pyproject (list: runs/WP6/files.txt, installer apart): **659 passed,
  2 skipped (test_loopback_allowlist.py:309 URL round-trips, pre-existing), 103 xfailed** — run twice, the second after the
  last SESSION-LOG edit (docs-readers.txt, docs-readers-2.txt).
- `tests/installer`: **73 passed, 3 failed** — `test_embedded_wheel_decodes_byte_exact_with_static_assets[ps1]`, `[sh]`,
  `[command]`: "embedded wheel version drifted" — the installers embed `schedule_forensics-1.0.320`, pyproject reads
  1.0.321. EXPECTED: red until the lead rebuilds the wheel and the nine installers. No other red.
- `ruff check .` All checks passed; `ruff format --check .` 2,647 files already formatted (ruff 0.16.9).

## The patch
/tmp/claude-0/s/633146967856/scratchpad/build/patches/CLOSE-on-419c1e0.patch (21,587,559 B; sha256 c900fcff…5771; private
GIT_INDEX_FILE: read-tree 419c1e0, add -A, diff --cached --binary 419c1e0). 54 files, listed in
patches/CLOSE-on-419c1e0.files.txt. PROOF: `grep -c '^src/'` = 0; `grep -c '^lodestar/LODESTAR.pyz$'` = 0; no
`diff --git a/src/` or `LODESTAR.pyz b/` header in the patch; `git diff --quiet 419c1e0 -- src lodestar/LODESTAR.pyz` in T
true; pyz sha256 4f34c4f2…5cf1b. REAL apply (not --check): the 419c1e0 versions of the patch's files extracted, `git apply
--binary` APPLIED, all 54 results `cmp`-equal to T. The patch carries the notes commits 26a9ba5 / 1b34899 (the zip among
them) and 323e2c1 as well as the verifiers' and my edits.

## Findings
- NOTE (brief vs record): the brief lists "the operator's test result" under NOT done; R-202 in
  b738/…/session20/LEAD-RULINGS-A186.md records "2.5.0 passes" (~17:28Z). Written as passed, with what they did NOT report
  (the compass on Windows; their Text4 / Flag13 file). R-202 is NOT in T's copy of that file (T ends at R-201): the lead
  commits it (WP5-V said the same).
- TEXT (the lead's file, not mine): R-202 line 286 gives the zip's `LODESTAR.pyz` as "4f34c4f2…ed47"; its sha256 ends
  "…5cf1b" (re-hashed from the zip's member and from T; SHA256.txt agrees).
- TEXT (WP-5's files, stale-narrow): ADR-0570 limit 14 and ADR-0575 §7 still call 2.4.0's ISO / "Mar 28 0026" year reading
  UNVERIFIED; WP4-V measured it drawn (labels "3/28/26"), WP5-V and I at the parser (`parse_date` of 2.4.0's and the frozen
  archive: year 26, year 26, 2026, 2099 for 0026-03-28 / Mar 28 0026 / 3/28/0026 / 1/15/0099). HANDOFF states the
  measurement and names the ADRs' older wording; amending the ADRs is the lead's call.
- NOTE: dates corrected from the draft: "dry run vs run" is R-193 (2026-12-18, the draft said 12-17); "equivalence refuted"
  dated 2026-12-18 (R-192).
- NOTE: CONTRACT.md / STAGE-RULES.md / NEXT-SESSION.md / NEW-SESSION-PROMPT.md deletion is unruled (R-202 (c) keeps the
  folder) — listed in HANDOFF as open for the lead.
- NOTE: NEXT-SESSION-PROMPT's own top card still reads "Ultracode on for a build stage …" (unchanged by design; HANDOFF wins).

## lead_ruling_needed
none.
