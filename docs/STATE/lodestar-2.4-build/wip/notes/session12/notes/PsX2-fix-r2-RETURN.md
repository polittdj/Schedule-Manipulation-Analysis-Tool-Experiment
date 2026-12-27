# PsX2-fix-r2 RETURN — FIXED (PsX2-v-r1 D1 + D2, on top of Ps-v1-r2 D1; tests only) · 2026-12-07 23:27Z · wt/PsX2 @ 584fba9b · notes/PsX2-fix-r2.md · model: Fable 5.2

CHANGED: ONE file, `tests/web/test_onepager_source.py` (1362 lines, sha ebea7fae…): base (487 lines) = byte prefix; PsX2-fix-r1's block kept (two comment sentences re-worded, no code line); my block appended (+12 ids; patch +875 −0). NO product byte: tracked diff == `scratch/PsX2/ps-base.diff` (cmp). Product defect: none found. Neither verifier defect judged wrong.

BUILT (every new name X2_ / _x2_ / x2_)
- THE CODE HOLD (D1; D2 by structure) `test_each_site_takes_its_line_from_one_direct_call_of_the_shared_function[6 sites]`: the site function's own code (inspect → ast): the typed statements (view, day, `source = <shared>(<view>, <day>, <program>)`) are statements of the BODY, once, the only binding of their names; parameters never rebound; `source` read ONCE, bare, in what the body returns last (export: `return Download(<renderer>(…, source=source, …), …)`, one Download, one renderer; page: the returned f-string's `data-source="{_e(source)}"`, the one data-source); the called names are the real objects, bound nowhere inside; no reflection. Eleven written-in departures per site are CONTROLS inside the test (R1/R8, R7, R2 shapes first), each named for its own reason.
- THE FAR LINE (D2 by behaviour; D1's cuts too) `test_each_site_says_a_thousand_items_and_whole_file_names_in_the_exports_frozen_words[6 sites]`: 1007-row list, 1000 on the slides (K 17), file names of 120 chars; the line typed whole ("· 1000 items ·", no comma, names whole): handed / page word == typed.

RED / GREEN on the final bytes (IMPORT printed first in every out file, `scratch/PsX2-fix-r2/out/`)
- build "51 passed in 23.39s". H's code (archive of 584fba9b src) "50 failed, 1 passed" — 14 base + 24 + my 12 by name; the four far EXPORT ids fail on H at their LAST line only (H hands the typed far lines: no export byte asked to move).
- THE VERIFIER'S SURVIVORS (its own copies R1 R2 R7 R8, copied, not new mutants): under PsX2-fix-r1's file "39 passed" x4 → "2 failed, 49 passed" each: CODE[site] + FAR[site] of its own site (pptx, compare, pdf, timeline).
- MUTANTS 12 (the brief's set, scratch copies, ONE edit each, no base test red): private f-string at each site —
  G "1 item"/"1 row": M01 pptx, M03 pdf, M05 compare_pptx, M07 compare_pdf "5 failed, 46 passed" (shared[site], on_a_deck[site], one_item export[site], one_item page[kind], CODE[site]); M09 #opHost, M11 #opcHost "4 failed, 47 passed" (page shared[kind-1], [kind-2], one_item page[kind], CODE[kind]).
  W exact words: M02, M04, M06, M08 "3 failed, 48 passed" (shared[site], on_a_deck[site], CODE[site]); M10, M12 "3 failed, 48 passed" (page shared[kind-1], [kind-2], CODE[kind]).
- The instrument: each clause of the code hold knocked out in memory → the test red naming the control only that clause sees (K1–K7); 124 further in-memory evasions "UNSEEN []"; the hold's readers under Python 3.10, 3.11, 3.12, 3.13: "departures [] | controls seen 11/11" x6.
- Order: new alone "12 passed, 39 deselected"; three far ids each alone "1 passed"; file twice "102 passed"; reversed "51 passed".
- On wt/Ps's PRESENT file (da640ea4…, 744 lines) + src, scratch snapshot: alone "25 passed"; + fix.patch (offset 257) "61 passed", ruff clean; 50 names bound, none in either file; merged file under the four survivors "2 failed, 59 passed" each.

RE-RUN (wt/PsX2, one file at a time): source "51 passed"; schedule_words "109 passed"; record_2_2 "22 passed" (tripwire); deck_exports "30 passed"; progress_layout "99 passed"; monolith_split_contract "88 passed"; guards precommit_blocklist "179 passed", round_site_ledger 3, audit_report_wp8 8, golden_provenance 17, intake_manifest 12, browser_resolver 5 (static); windowless_subprocess 15.
GATE: ruff check "All checks passed!"; format "2025 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0.
DELIVERED: `scratch/PsX2/fix.patch` refreshed (on the base == the worktree file, cmp). `git status --porcelain`: Ps's six paths only.

QC-3 — WHAT FELL: the verifier's pin.py shape ("bound once, read once") passes a line altered WHERE IT IS READ (`source=source.replace(…)`) and a second way out; the hold was widened before the first edit (the read) and before freezing (the way out, reflection).

UNVERIFIED / FOR THE LEAD
- Cost: the far line adds about 11 s (a 1000-row deck laid out once per kind): the file 13 s → 23–26 s.
- Price: a refactor of the six sites' line turns its CODE id red even if the words stay; the message prints what it found; G5 (Pj, D2e) must keep the typed statements or re-type `_X2_CODE`.
- Limit (said in the file): the hold reads the six functions' own statements — not the insides of the shared function, the view function, the renderer or `_e`, not a helper a site might call, not a store into the session before the view is asked for. A departure outside the six functions keyed on a count past 1000 is seen by no test.
- The code hold's teeth beyond the 16 copies above are shown in memory only. The test file ran under Python 3.13 only (3.11: the readers alone).
- Top docstring still says "fourteen of the fifteen" (base, append only; 51 tests). Not run: browser files, lodestar_server, lockstep. _COMMON-R3's wider reading list not read.
- The relayed question (which model fixes): this step ran on Fable 5.2, in this session; the decision is the lead's and the operator's.
