# Ps-fix-v1 RETURN — FIXED (D1, D2) · 2026-12-07 19:13Z · wt/Ps @ 584fba9b · notes/Ps-fix-v1.md · scratch/Ps-fix-v1/

Files changed (2, both R-42's): `tests/web/test_onepager_source.py`; `src/schedule_forensics/web/onepager_common.py` (comment only).

**D1 FIXED (tests only).** The `lodestar` fixture carries `LODESTAR_WINDOW` (2026-03-04..03-31) on BOTH slots; typed by hand: `LODESTAR_TIMELINE` "· 2 items ·" (tasks on 3/2, 3/3 off), `LODESTAR_COMPARE` "· 3 rows ·" (row 1 off; row 2 stays, its current side on the window's first day); whole = 4 each, asserted as a control. Docstrings made true.
- Before, V4 vs old file: "13 passed in 4.48s" (gap reproduced).
- Build: "13 passed in 3.93s".
- V4 (`onepager_pdf`, `st.onepager`): "1 failed, 12 passed" — `…shared_source[render_onepager_deck_pdf]`, "4 items" != "2 items".
- V4t (`compare_pdf`, `change_log_doc(st)`; Ps-v1's UNVERIFIED twin, now run): "1 failed, 12 passed" — `[render_onepager_compare_deck_pdf]`.
- V4p (both pptx sites): "8 failed, 5 passed", both pptx ids by name.
- V3 (source word, no slide): "1 failed, 12 passed" — the control.
- H's code + new file: "12 failed, 1 passed"; the LODESTAR ids fail PAST `handed == typed` (H's own f-strings hand the typed lines).
Mutants: 4, scratch copies, restored (V4, V4t the brief's; V3, V4p mine — one over a strict cap of 3).

**D2 FIXED (comment text).** Now: "LODESTAR serves neither page: its EXPORT routes hand the actions its own name (`web/lodestar_shell.py`'s `NAME`). Its studio's source word is no part of stage Ps — stage D2e builds it (ruling R-43)." Probe `d2_comment.py` (comment vs tree; studio state executed): old "VERDICT: RED" exit 1, new "VERDICT: GREEN" exit 0. Five changed lines, all comments; AST equal; 14 exports' sha256 identical, old vs new.

RE-RUN: words census "109 passed"; record_2_2 "22 passed"; deck_exports "30 passed"; progress_layout "99 passed"; lodestar_server "197 passed"; monolith "88 passed"; guards 17 files green; pyz "2 failed, 34 passed" and installer "1 failed, 74 passed" = lockstep, REBUILD NEEDED (as before).
GATE: ruff "All checks passed!"; format "2025 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0.

UNVERIFIED: whole directories, browser files, py310 module not run; released-reader run not re-executed.
FOR THE LEAD: no LODESTAR id of this file runs unwindowed any more.
