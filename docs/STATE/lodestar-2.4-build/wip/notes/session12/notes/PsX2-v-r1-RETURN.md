# PsX2-v-r1 RETURN — FIX-NEEDED (tests only) · 2026-12-07 22:37Z · wt/PsX2 @ 584fba9b (read and run only) · notes/PsX2-v-r1.md · model: Fable 5.2

PRODUCT: nothing wrong found (six producers, no seventh; build: page == pptx == pdf at 1000 items and at 58/60-char file names). Scratch: scratch/PsX2-v-r1/ (probes, out, mut/R1-R8, H, merge).

CHECKS THAT HOLD
1. Scope: base (487 lines) is a BYTE PREFIX of the file (780 lines; 0 removed, +293); fix.patch on the base == the file (cmp); tracked diff == ps-base.diff (cmp); the only non-cache file newer than the copy is the test file. No existing test edited, no src byte moved.
3. Real paths: LODESTAR's HTTP routes, Polaris²'s GET / pptx route, the actions themselves; renderer spied where the action looks it up and still called. On H the four one-item export ids fail ONLY at their last line.
4. New alone "24 passed, 15 deselected"; whole "39 passed"; twice "78 passed"; reversed "39 passed". H's code "38 failed, 1 passed" (all 24 new by name).
5. The four one-item constants are single string literals (AST); 8 exports on H's code, line read from the EXPORT BYTES == typed ("1 items" / "1 rows"); the 8 sha256 equal H vs build.
6. ruff "All checks passed!"; format "2025 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0. schedule_words "109 passed"; record_2_2 "22 passed".

MUTANTS (8 = cap; scratch copies, ONE file each, import printed under the copy)
KILLED by name: R3 #opHost .strip() after the call "2 failed" (page shared[timeline-1/-2]); R5 a LOCAL def of the shared name inside onepager_pdf "2 failed" (shared, on_a_deck […deck_pdf]); R6 #opcHost hands the whole comparison "7 failed"; R4 aliased import in onepager_actions "6 failed" (identity — a false red, loud).
**SURVIVE "39 passed", gate-clean (ruff / format / mypy on the copy), behaviour changed:**
R1 onepager_pptx: shared call, then .replace(f"· {n} items ·", f"· {n:,} items ·") — also green: record_2_2 22, deck_exports 30, schedule_words 109, lodestar_server 197, progress_exports 167, pptx_roundtrip 73. 1000-item list: pptx "· 1,000 items ·"; H, page, pdf "· 1000 items ·".
R7 onepager_pdf: shared under 1000 items, a private f-string from 1000 — the same six files green. pdf "· 1,000 items ·"; H, page, pptx "· 1000 items ·".
R8 #opHost: R1's twin — 8 page files green. Page "· 1,000 items ·"; its pptx and pdf "· 1000 items ·".
R2 #opcHost hands replace(cdoc, prior_source=…[:30], current_source=…[:30]) — 8 page files green. Names of 58 / 60 chars: page "Prior: FY2028 Integrated Master Sched · Current: FY2028 Integrated Master Sched · …"; pptx and pdf both names whole.

DEFECTS
1. A site that rewrites the shared line after the call, or branches away from it, only on a count no test feeds is unseen (X2's class one boundary on: 1000 instead of ONE) | R1, R7, R8 "39 passed" + the files above; export bytes moved (R1, R7), page word != export (R8) | each of the six sites red BY NAME when its `source` is anything but ONE direct call of the shared name, handed on untouched — probes/pin.py shows such a hold (the site function's own code by inspect/ast: `source` bound once to shared(<view>, <made>, <generator>), read once, the shared name not rebound): build "RED SITES []", R1 / R7 / R8 red by site. A line typed at 1000 items closes these cuts only.
2. No test feeds a site a file name past 28 characters, and the stand-in reads no argument | R2 "39 passed" + 8 files; page names cut at 30, exports whole; SOURCE_NAME_MAX = 120 | each of the six sites red by name when the document it hands the shared function is not the session's view: the as-it-is line typed by hand for file names at the 120-char cap (page word == handed == typed), or defect 1's hold (the argument is the bare view name; pin.py: R2 red at `compare`).

FOR THE LEAD
- src is NOT byte-equal to wt/Ps's: onepager.py, onepager_common.py, onepager_compare.py differ in comments / docstrings only (AST equal x4); wt/Ps moved AGAIN at 22:21Z (test file da640ea4…, 744 lines).
- fix.patch on wt/Ps's PRESENT file (offset 257): "49 passed", ruff clean, 20 names, no collision; R1, R2, R7, R8 survive the merged file too ("49 passed" x4).
- Everything PsX2-v asked for holds (identity, the deck's typed 130, the cut / trim, the collisions). The survivors all keep the shared call and add a departure that is a no-op on every tested input: whether to close that class (a structural hold, loud on any refactor of the six lines) is yours to rule.
- Top docstring still says "fourteen of the fifteen" (39 tests). The relayed question (which model fixes): this step ran on Fable 5.2; the decision is yours and the operator's.

UNVERIFIED: the fixers' M01-M12 (testimony); the survivors' twins at the other sites; a "1 item" grammar inside the shared function (red by the typed lines, by reading); browser files, lockstep.
