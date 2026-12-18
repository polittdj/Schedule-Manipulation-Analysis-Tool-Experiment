# Ps-fix-v1-r1 RETURN — FIXED (D1, D2, D3) · 2026-12-07 19:54Z · wt/Ps @ 584fba9b · notes/Ps-fix-v1-r1.md

Files changed (2, R-42's; D1, D2 tests only): `tests/web/test_onepager_source.py`; `src/schedule_forensics/web/onepager_common.py` (one docstring's text).

QC-3: all four mutants survive the old file ("13 passed" x4); nothing fell.

**D1 FIXED.** `[timeline-2]` / `[compare-2]` use `_capacity_rows(130, 7)`: by hand 7 "Early" rows (2/2–2/6, before WINDOW's 3/8) + 130 inside = 137; typed lines stay "· 130 items ·" / "· 130 rows ·"; control, all four ids: whole list / comparison (`change_log_doc`) == 137 (3 at K 1), absent from the typed line.
- Build: "15 passed in 6.76s".
- M3: "2 failed, 13 passed" — `…hands_the_renderer[timeline-2]` ("137 items" != "130 items").
- M3c (Compare twin): "2 failed, 13 passed" — `[compare-2]`.

**D2 FIXED.** `test_law_1_…` runs on `(kind, slides)`: ids `[timeline-1|compare-1|timeline-2|compare-2]`; control: pages blob present; every K = 1 assertion on the deck.
- M4: "1 failed, 14 passed" — `test_law_1_…[compare-2]` (census).
- M4t: "1 failed, 14 passed" — `test_law_1_…[timeline-2]`.
- H's code + new file: "14 failed, 1 passed" (the control). V4, V4t, V3 re-run: red by name.

**D3 FIXED.** Now: every exported slide and PDF page carries it; Polaris²'s page as `data-source` of `#opHost` / `#opcHost`; the studio's word and printed sheets "no part of stage Ps: stage G5 builds them (R-43, R-44)". Probe `d3_docstring.py` (exports, pages, studio executed): old "VERDICT: RED", new "VERDICT: GREEN". Only that docstring differs (AST equal with it blanked); 20 exports' sha256 identical.

Mutants: the brief's four, none mine.

RE-RUN: words census "109 passed"; record_2_2 "22 passed"; deck_exports "30 passed"; progress_layout "99 passed"; monolith "88 passed"; lodestar_server "197 passed"; six page files "76 passed"; guards 17 files green; pyz "2 failed, 34 passed", installer "1 failed, 74 passed" = REBUILD NEEDED.
GATE: ruff "All checks passed!"; format "2025 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0.

UNVERIFIED: a real print; whole directories, browser files, py310 module; released-reader run.

FOR THE LEAD: same class as D3, NOT fixed (comments, outside my defects): `web/onepager.py:840`, `web/onepager_compare.py:956` "what a printed sheet of this page says" — false until Pj. The file holds 15 tests (was 13).
