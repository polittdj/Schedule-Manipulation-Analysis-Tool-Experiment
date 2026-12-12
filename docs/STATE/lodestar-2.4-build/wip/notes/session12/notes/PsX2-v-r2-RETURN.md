# PsX2-v-r2 RETURN — FIX-NEEDED (tests only) · 2026-12-08 00:03Z · wt/PsX2 @ 584fba9b (read and run only) · notes/PsX2-v-r2.md · model: Fable 5.2

PRODUCT: nothing wrong found (build == H: 12 one-item / far exports by sha256; my 1001-item lists by line; page == pptx == pdf). Scratch: scratch/PsX2-v-r2/ (probes, out, mut/N1–N6b, H, PsNow, merge, py311).

CHECKS THAT HOLD
1. Scope: base (487 lines) is a BYTE PREFIX of the file (1362 lines; 0 removed, +875); fix.patch on the base == the file (cmp); tracked diff == ps-base.diff (cmp); nothing else newer than the copy. No base test edited, no src byte moved by PsX2.
3. Real paths: the functions the holds read ARE the ones the routes run (app / lodestar.server identities True x4).
4. Appended ids alone "36 passed"; whole "51 passed"; twice "102 passed"; reversed "51 passed"; four single ids each "1 passed". H's code "50 failed, 1 passed" (all 36 by name; far / one-item export ids red at their LAST line only).
   **Python 3.11 (CI's other interpreter, the fixer's UNVERIFIED): whole file "51 passed, 1 warning"** (scratch venv, known-good pins).
5. X2_ONE_* / X2_LODESTAR_ONE_* / X2_FAR_* are single string Constants; H's EXPORT BYTES (pptx text, pdftotext) say them, 12 exports, "BAD []".
6. ruff "All checks passed!"; format "2025 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0. schedule_words "109 passed"; record_2_2 "22 passed".
   Merge: PsX2's file on wt/Ps's present src "51 passed"; fix.patch on wt/Ps's present file (offset 257) "61 passed", in-tree ruff clean, no name bound twice.

MUTANTS (8 = cap; scratch copies, ONE file each, import printed under the copy)
KILLED by name: N4 a copy in the exports' exact words through a keyword-only DEFAULT named timeline_source on onepager_pdf "3 failed" (shared, on_a_deck, code hold […deck_pdf]); N5 onepager_compare's own _e, unescaped past 600 chars "1 failed" (code hold[compare] ALONE — no behavioural test sees it).
N3, N6 (first cuts, a private f-string saying "rows"): "51 passed" here, red in schedule_words ("carries a sheet word and is not typed").
**SURVIVE "51 passed", census "109 passed", gate-clean (ruff / format / mypy on the copy), behaviour changed (1010-row list, 1001 on the slides):**
N1 onepager_pptx: after the typed line, `if len(doc.items) > 1000: return _long_deck_pptx(…)` — also record_2_2 22, deck_exports 30, lodestar_server 197. pptx bytes "· 1,001 items ·"; H, page, pdf "· 1001 items ·".
N6b #opcHost: `if … len(cdoc.rows) > 1000: return _long_compare_page(…)` — 4 page files green. Page "· 1,001 rows ·"; pptx, pdf "· 1001 rows ·".
N2 #opHost hands the WHOLE list: `st.onepager_window = None` before the typed view statement past 1007 rows, put back after — 4 page files green. Page "· 1010 items ·"; pptx, pdf "· 1001 items ·".
N3b compare_pdf: `me: Any = sys.modules[__name__]; me.compare_source = <its own>` round the typed call past 1000 rows (none of _X2_REFLECTION) — record_2_2, deck_exports, lodestar_server green. pdf bytes "· 1,001 rows ·"; H, page, pptx "· 1001 rows ·".

DEFECTS
1. A way out the code hold does not read | N1, N6b "51 passed" + the files above; build: 3 returns in each of the six functions, N1 / N6b: 4 (probes/ways.py) | each site red BY NAME when its function has any `return` but its typed ones.
2. A store through an attribute round the typed statement | N2, N3b "51 passed" + the files above; build: exports store through NO attribute, each page through its four st.…_msg / …_is_error names; N2 adds st.onepager_window, N3b me.compare_source | each site red BY NAME on any attribute / subscript store but the typed set. (Both at once: the site function's WHOLE body pinned as Python reads it — probes/pin3.py: build 3.13 == 3.11 == wt/Ps's present src; N1, N2, N3b, N6b differ at their own site only.)
3. (minor, comment) line 547 "(the longest is under 150)" | len(X2_FAR_COMPARE) == 331 | true at this head (the stand-ins, 429 / 472, are still the longest).

FOR THE LEAD
- Third round of ONE class (a departure that is a no-op on every tested input: count 1 → 1000 → past 1000 by a way out / a store). It ends only at the whole-body hold of the six functions; its price: a re-pin at every edit of them (Pj edits both page bodies). Where the boundary sits is your ruling.
- src is NOT byte-equal to wt/Ps's: three files, comments / docstrings only, AST equal (wt/Ps moved 22:22Z).
- The relayed question (which model fixes): this step ran on Fable 5.2, as the PsX2 fixers' notes say of theirs; the decision is yours and the operator's.

UNVERIFIED: the survivors' twins at the other sites; the fixers' M01–M12, VR runs and in-memory teeth (testimony); browser files, guards, lockstep.
