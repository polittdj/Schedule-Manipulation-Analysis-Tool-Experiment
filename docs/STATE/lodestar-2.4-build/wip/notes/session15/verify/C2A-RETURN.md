# C2A-RETURN (R-95) — DONE for the WHOLE C' unit; REBUILD NEEDED
VERIFIED predecessor's C' by running: stopped_tasks 16p, test_lodestar_schedule 28p, F3 file 30p (not rebuilt).
R-95 BUILT (tests only): progress_layout — TABLE (fixture -> S0 entry, premise test x4: reader == table to the minute),
`_done_point`/`_table_stop` (table-only), TABLE_STOPS; witnesses 6997/4136 (SSI prior, current, LTF2) -> None, old value +
table stop + done point arithmetic in the comment; +6 hand witnesses (3951/4074 per SSI side, 1468/3981 LTF2 — LTF2 has no
unsplit candidate, so boundary ones: stop AT the done point); census = want - table-stopped, 23 per document.
progress_exports — SSI_SPANS minus 3849/3858 (hand reason). stopped_tasks — new 3849/3858 no Done part / no Done mark test
(pptx/pdf x SSI-T/SSI-C, with a positive control 6673/7199).
PINS MOVED: listed in the structured return (built_or_checked).
RED (S1 behaviour, red0): layout 7f, exports 10f, stopped 16f (4 new). GREEN: 109p / 167p / 20p.
MUTANTS (r95/mutants): M1 at-or-before red in layout (3951x2, 1468, 3981, census) + stopped; M2, M3, M6, M7 red by name.
GATE: ruff, format, mypy (195), bandit 0 clean; deck_layout 23p, deck_exports 30p, lodestar_schedule 28p;
test_lodestar_pyz 2 lockstep reds -> REBUILD NEEDED.
NOTE: F3's per-case "unshaded" assert (predecessor) calls `ls.unshaded_why` — the code under test (its digest pins are the oracle).
UNVERIFIED: browser render of the notice in the four views (predecessor's, unchanged).
