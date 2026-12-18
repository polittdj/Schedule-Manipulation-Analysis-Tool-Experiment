# SRC-RV notes (Fable 5.2; the re-verify of SRC-FIX, lead rulings R-195 / R-196 / R-197) — 2026-12-18 09:08Z-…

$B = /tmp/claude-0/s/633146967856/scratchpad/build. T = $B/wt/R34. Nothing in T edited (ruff --no-cache, mypy --cache-dir in my
tmp, pytest -p no:cacheprovider, PYTHONDONTWRITEBYTECODE=1); nothing committed or pushed; /home/user/b738 untouched; T's archive
not rebuilt. My trees ($B/mut/SRC-RV/): P0 = `git archive 0b4dac7`; TB = P0 + R34-final-on-0b4dac7.patch (the tree BEFORE this
loop); TF = P0 + FREEZE-on-0b4dac7.patch; M = a copy of TF for mutants (each edit restored and filecmp'd against T); PZ = a copy of
TF with the archive rebuilt. Instruments (mine): $B/runs/SRC-RV/instr/; outputs: $B/runs/SRC-RV/. Every in-process run printed MODULE.

Read whole: SRC-FIX-RETURN.md, SRC-FIX.md, R34-V2-RETURN.md, WP2-A-RETURN.md, WP2-A-E10F1-repro.py, EF-SCOPE.md's A-R row + header,
LEAD-RULINGS-A186 R-193 … R-196, the loop's diff TB -> T (src 364 lines, tests 740 lines: runs/SRC-RV/loop_src.diff, loop_tests.diff).

## Plan (QC-3: what each check could refute)
0. identity: P0 + FREEZE == T (file list + bytes + x bit); red-first: TB differs in 13 files.
1. hunks: every src hunk named to A-G (read the diff whole) + AST with docstrings blanked (ast_eq.py; red-first on a one-token edit).
2. A: a_doors.py (288 values, 82 digit lengths 1 … 4,300, 87 requests per value: form + JSON mapping doors, script / no-script
   uploads, Compare both slots, restore of its own decks, swap, undo / redo, 11 GET routes), heading oracle = Fraction;
   red-first on TB. a_archive.py: the rebuilt archive as a program on 3.13.18 and 3.10.20 `-I`. a_headings.py + LAW 2 for ordinary files.
3. B: b_scrub.py in chromium 158: the whole slider walked by keys on 11 slides (8 years + 3 crossings), commits, the server's words,
   the script's red line vs the server's x, LSSlide.days, the two demos; red-first on TB. grep census of date constructions.
4. F: f_arith.py (integers / Fraction oracle), f_real.py (the real shade_shows of TB and T, 40.9 M decisions each), f_door.py
   (a doctored record through the real restore door); law2_run.py + law2_cmp.py (72 schedules x 2 mappings x 6 states x 4 carriers).
5. C / D / G as shown: c_lists.py, d_render.py, g_page.py (served HTML + DOM), g_truth.py (the sentences against the exports).
6. mutants: mut.py + mut_defs.py — E2 (V2's 12), E1 (V1's 7), mine A / B / C / D / F / G (31), wider batteries for survivors.
7. LAW 1: the two print modules on T, each whole and alone. 8. statics, anti-weakening (antiweak.txt), DD's census.

## Instrument errors of mine, corrected before any verdict
- pop_prep ran `git ls-files` in a tree with no .git (0 files): RVGIT added.
- a_doors' expected headings for the Compare CURRENT slot counted three extras where two were added: 5 false "wrong".
- mut_defs used `decimal.ROUND_…` in a module that imports only the names: replaced by the mode strings.
- b_scrub's first step presses Home on a slider already at 0 (year 9998: the data date 2026 is left of the slide): no input
  event, so the box keeps the committed 2026-09-30 — 1 false "wrong" of 786 walk checks, the same on TB. Not a defect.
- law2_cmp called a width change of the re-headed column UNEXPLAINED until the `<col width>` token was named (26 -> 16).
- d_render indexed a short openpyxl row; f_arith's exact rational rounds 1/640-type ties half-even where float round() goes
  the other way (520 pairs): the float's own six-place value is then taken (Fraction of its repr); f_real uses integers only.
- A lead pytest (pid 29728, cwd /home/user/b738, TMPDIR tmp/lead) ran beside my runs the whole time: not mine, not touched.

## Results: see SRC-RV-RETURN.md
