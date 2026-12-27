# Lane P — BUILD ROUND (session 18, lead A184): P1 (the sheet) + P2 (the guard and the words), ONE builder, ONE verify loop

THE DESIGN: `$B/lanep/DESIGN-P-v3.md` (read WHOLE), ruled by R-169 (Q-a … Q-j YES; R-100 Q2-Q12 stand) and R-168. Testimony that
fed it: `$B/lanep/ATTACK-P2.md`, `$B/notes/P-A2.md`, `$B/notes/P-F2.md`. The prototype patch `$B/lanep/P-v3.patch` applies to
ba09ff5 — a STARTING POINT, not evidence: every witness is seen RED on the untouched tree before your change and GREEN after.
Harnesses (scratch; re-run, prove red first): `$B/lanep/dlg2/` (P-A2: `run_red.py`, the real-dialog driver) and
`$B/lanep/dlg2/p-f2/` (P-F2: `run_ls3.py` real dialog with selections, `pdfm3.py` the CI-shaped route + joined strip reader).

T = `$B/wt/PB` (detached at ba09ff5 = #738's code). The BUILDER edits ONLY in T, ONLY the files below; the lead commits.

## FILES THE BUILDER OWNS (v3 §5, P1 + P2, plus the README sentence by R-169)
- `src/schedule_forensics/web/static/lodestar_studio.css` — the print block's `.ls-print-page` rule and its comment (P1);
  the guard block appended after the print block (P2).
- `src/schedule_forensics/web/lodestar_shell.py` — `_HEAD` (printguard.js FIRST), `print_guard()`, `PRINT_GUARD_NOTICE`,
  `PRINT_NOTHING`, `frame()`'s one line.
- `src/schedule_forensics/web/lodestar_launch.py` — the import, the head's script, the guard after `.ls-root`.
- `src/schedule_forensics/lodestar/server.py` — `STATIC_ASSETS` (printguard.js FIRST) and its comment ONLY.
- `src/schedule_forensics/web/lodestar_studio.py` — `_export_section()`'s one sentence ONLY.
- `src/schedule_forensics/web/static/lodestar_studio.js` — the palette label ONLY.
- `lodestar/README.md` — the export bullet's Print sentence + its limits lines (the operator's words to change: mark them so
  in your notes) and the one Q-g sentence.
- NEW `tests/lodestar/test_lodestar_print_sheets_browser.py` (W1-W5), NEW `tests/lodestar/test_lodestar_print_guard_browser.py`
  (W6-W12), and the moved pins of v3 §8 (13 entries incl. 8b) — each BY NAME, the old line kept in a comment with its ruling
  (R-169 / R-100 Q7), listed in your return. ANTI-WEAKENING: no other existing assert changes.
- `tests/lodestar/test_lodestar_progress_page.py` — the docstring, the A6 TIGHTENING and the `under-the-foot` comment (pin 12).
- `tests/lodestar/test_lodestar_page_hygiene.py` — the translate test's docstring only (pin 13).
NOT YOURS: `printguard.js` (a POLARIS file: unchanged, Q-b), `lodestar/LODESTAR.pyz` (do NOT rebuild: the lead rebuilds at
carry-in; name the lockstep reds "REBUILD NEEDED"), any POLARIS module, any file lane R or DD owns.

## STEP 1 — P-B, the BUILDER (Opus high). Notes `$B/notes/P-B.md`; RETURN `$B/notes/P-B-RETURN.md`.
QC-3 first (the premises your build rests on, each attacked on the untouched T). Then P1, then P2, each witness RED on T first
(command + summary line in your notes), then GREEN. The mutants of v3 §7, each RED BY NAME in a COPY (`cp -r T $B/scratch/P-B/mN`),
INCLUDING the three v3 left owed: mInkZone (the K = 1 zone's own print-color-adjust), and the id-boosted and the layered hide
copies removed one at a time under a hostile page rule that forces a body child visible (ADR-0566's twins). CI cannot run the
real dialog: the new test files use `page.pdf()` / the event route only (v3 §6), `chrome_kwargs()`, no Xvfb; the twin's deck
witness is Java-gated like `test_lodestar_server.py`'s `_needs_java`. THE GATE (common brief): every test file that names a
thing you changed (grep `tests/` for each name), one file per run; ruff check / ruff format --check / mypy src/ / bandit;
`node --check` on the JS you touched; a std-lib probe of every archive module you changed under python3.10.

## STEP 2 — P-V1, the FIRST VERIFIER (Opus high; ADR-0564's Fable first verifier NOT met — say so). Notes `$B/notes/P-V1.md`.
Edits nothing tracked. Verify against v3 and R-168 / R-169, not against the builder's notes: (1) `git -C T diff` read WHOLE — only
the owned files, only v3's change; (2) every witness W1-W12 red on ba09ff5 (a clean worktree or `git stash`-free copy) and green
on T; (3) every mutant of v3 §7 + the three owed, each RED BY NAME (in copies), and your OWN mutants of the LAW 1 guard (hunt
the class: a rule or a listener that can be dropped without a test going red); (4) the BUILT archive: build it in a COPY
(`python tools/lodestar/build_lodestar.py` there), serve it under `python3.10 -I`, and run the headed battery D1-D8 in the REAL
dialog (prove the harness red first with `run_red.py`; re-run a timeout ALONE once; never read a "Print preview failed." run) —
D7 R-168's select-all on K = 1 and K = 3, D8 the selection rows (the scripting-off partial row must still be ONE blank UNMARKED
sheet: the disclosed limit; a MARKED one is a change to report, not a pass); (5) the 13 moved pins read one by one
(anti-weakening: each moved for its stated reason, nothing loosened; 8b an exact list); (6) the gate on T and
`tests/lodestar/test_lodestar_py310.py` with LODESTAR_PYTHON310 set, on the archive built in your copy; (7) the README / studio /
palette sentences TRUE against what the build does. Each finding PRODUCT / TEETH / TEXT / NOTE with a reproducer and its printed
line. RETURN `$B/notes/P-V1-RETURN.md`; set lead_ruling_needed to a one-line list of your findings' ids when there is ANY
PRODUCT or TEETH finding (the lead rules before any fix), else empty.
