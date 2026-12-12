# D2c-builder RETURN — status BUILT (worktree $B/wt/D2c @ e3c2e81; notes $B/notes/D2c-builder.md)
BUILT: pptx `LANE_TONE` (1E3C64 D99464 26512C 502967 D1B060 6DB3B3 682133 37461F 30486B 5B472E), `_ROUND_F`, `done_span_points`, `_finished_part`
(span `Done part: X` per R-2, mark `Done mark: X` iff px<x1), `_label(runs)` + slack run (`_MUTED`/inside ink), legend `progress`/`slack` (`Legend: driving slack`);
pdf `_Page.clipped`, `_finished_part`, `_label(runs)`, `_legend_glyph(..., pt=)`; pdf imports pptx `_ROUND_F` (own literal dropped). min ink:tone 8.37, mark:hue 4.78.
RED/GREEN: new `tests/reports/test_onepager_progress_exports.py`: unchanged src `90 failed, 12 passed` (12 = brief's PINS) -> `102 passed in 8.43s`.
Counts span/mark/run: TL 4/2/0, CMP 4/3/0, SLK 1/0/4, NEG -/-/4, INS 0/0/2, SSI-T 5/4/0, SSI-C 5/4/9.
MUTANTS (7, scratch copies, all red by name): M1 span[TL|CMP|SSI-T|SSI-C]x2 +left-end; M2 slack_run x8; M3 mark x10; M4 lane_tone + legend x6; M5 span_points x44; M6 alt_text[SLK|SSI-C]; M7 span[pptx|pdf][TL|CMP].
PINS MOVED: none. TRIPWIRE test_record_2_2 `22 passed`. Z1/Z2/Z3 (`-k stage_c_head or committed_24h`) `10 passed`; progress_layout 99; painters `100 passed` unedited.
Must-hold + ~35 files importing pptx/pdf: all green (lists in notes); pdf_export `2 failed, 40 passed` (pdfdetach, env-only); onepager_deck `42 passed, 6 skipped`.
test_lodestar_pyz lockstep 2 red: REBUILD NEEDED.
GATE: ruff/format clean, mypy "no issues in 195", bandit 0. 3.10 probe OK. TL bytes pptx 8693->9421, pdf 3511->3687. Renders: none (no budget).
FILES: src/schedule_forensics/reports/pptx.py, pdf.py; NEW tests/reports/test_onepager_progress_exports.py.
QC-3: every premise P1-P9 re-run on the worktree stood; nothing fell.
UNVERIFIED: LibreOffice's drawing of a custGeom span (interop green but carries no progress deck); PPTX span unstroked vs PDF re-stroked edge; 1-pt mark under an inside label (D2e/Pe).
NUMBERS (stage E): the ten tones; 4.5/3 ratios; radius 0.16667, 8 per arc, S-H clip; mark 1 pt strict <; span p.x0..progress_x; legend 6 of 10 pt.
LAW 1 (stage E): descr unchanged (pin+M6); run only where layout sets slack; names via _attr/_mark (marks test both slides); unselected sentinel nowhere (raw+inflated).
