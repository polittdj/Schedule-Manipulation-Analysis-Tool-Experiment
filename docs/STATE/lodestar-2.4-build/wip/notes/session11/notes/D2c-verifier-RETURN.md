# D2c-verifier RETURN — status PASS (worktree $B/wt/D2c @ e3c2e81 + uncommitted; never edited)

DEFECTS: none blocking. Findings for the lead:
1. TEST GAP (not a build defect): brief item 3's PDF span stroke (`line _WHITE 0.5`) is pinned by no test. Mutant in scratch (`line=None` on `Done part:` in pdf.py), `pytest tests/reports/test_onepager_progress_exports.py` → `102 passed in 9.44s`. Suggestion: D2e/Pe render check, or one assert on ` 1 1 1 RG 0.5 w` in the span block.
2. M6 as I built it (descr gains `slack`/`done_part` on the Compare current bar only) → red `alt_text[CMP]`, `[SLK]`, `[SSI-C]`. `[TL]` was not mutated.

RAN (one pytest at a time):
- RED: the new test file over a `git archive e3c2e81` copy → `90 failed, 12 passed in 8.92s`. The 12 passes are the brief's PINS: INS span ×2, SLK/INS marks ×4, no-run ×2, alt-text ×4. The reds fail for the right reasons (AttributeError `done_span_points`/`LANE_TONE`, `[] == ['Done part: …']`, legend fill `8C6D46`, no ` DS` run).
- GREEN: build → `102 passed in 8.74s`. Counts (span/mark/run): TL 4/2/0, CMP 4/3/0, SLK 1/0/4, NEG 4 runs, INS 0/0/2, SSI-T 5/4/0, SSI-C 5/4/9. `LANE_TONE 1E3C64 … 5B472E`. min ink:tone 8.37, min mark:hue 4.78.
- Must-hold and every importer: record_2_2 `22 passed` (tripwire). progress_layout `99 passed` (Z1/Z2/Z3). painters `100 passed`. schedule_shapes 8, pptx_roundtrip 73, legend_caption 31, deck_fallback 28, onepager_deck `42 passed, 6 skipped`, session_payload_done_part 62, _uid 41, _schedule 94, onepager 45, links 66, metrics 13, xml_corpus 8, web bar_ink 91, compare_page 18, data_date 7, ui_control_effect_census 59, lodestar_schedule_words 110, libreoffice_interop 21.
- Expected reds: pdf_export `2 failed, 40 passed` (the two pdfdetach tests, environment-only). pyz `2 failed` (lockstep): REBUILD NEEDED.
- Gate: ruff clean, format clean, mypy "no issues in 195", bandit exit 0. No new `assert` in src.
- Probes:
  - Excel lists, 93 of 648 sampled: byte-identical to HEAD, 0 `progress_x`, 0 slack.
  - Py3.10: TL/SLK/NEG/INS/SSI-C render byte-identical to 3.13.
  - Paint order: bar → span → mark/check → label → dates.
- M7 → red by name `span[pptx|pdf][TL|CMP]`.

UNVERIFIED: LibreOffice/PowerPoint drawing of a custGeom span (interop covers no progress deck); by-eye items (R-3). NUMBERS/LAW 1 lines await stage E.
