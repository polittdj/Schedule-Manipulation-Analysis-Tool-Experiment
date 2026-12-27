# G3-CRITIC RETURN — GAPS (@52435142; probes in scratch/G3-CRITIC/probes)

1. UNRULED: Q-Px1 and the POLARIS² half of D2p are still pending (A177:27-29; rulings stop at R-20). If Q-Px1 is "drop", `test_session_payload_uid.py:704/:846/:875` move too: the sentence is split across two lines there, so a one-line grep misses them. AMEND: rule both; add that file to Px's conditional OWNS.
2. `test_lodestar_schedule_page.py:1673` pins the pptx subtitle `EXCEL_CROWDED_SUBTITLE` and is not in Px's OWNS (PLAN-R:117 asks for "every left-off pin"). `probes/crowd.py`: `DECK K 7 … in old: True in any deck page: False`. Pb owns the file in G4 (PLAN-R:119). AMEND: Px gets :1673, Pb keeps :1672.
3. Words census: pptx.py and onepager_actions.py are in `SENTENCE_MODULES` (schedule_words:956-968). `probes/census.py`: `compare_pptx`/`compare_pdf` carry `' rows · …'`. A moved body is a new qualname, and the census fails on it (CI-fix.md:24). AMEND: give Px R-12's typing rule.
4. Gate: grep finds no tests/guards, tests/installer or `--cov` in either draft or in _COMMON-R2. PLAN-R §3 (:136-148) is the subset that missed the four reds on G1's push (S11-lead:22). Px edits 5 archive members plus the wheel. AMEND: run guards and installer, then the whole suite with `--cov`, before the push.
5. Px's F3 lacks P-PLAN F3's real-file pair (:380-387). Both are on the committed `Large_Test_File.mspdi.xml.gz`: `'Plng Pkg' 46 6.02 K 1 page1==old True`, `'Honeycutt' 75 5.0 K 1 True`. AMEND: add both.
6. `page_space_painters.SYMBOL_CLASSES = frozenset({"lss-legend-new"})` (:189, committed by D2b). D2p:58 assumes no new role. AMEND: grant D2p `lss-legend-ds`/`opc-legend-ds`.
7. D2p's LAW 1 test T10 covers LODESTAR only (D2p:112). AMEND: give `opc-slack` a twin if the POLARIS² half is built.

(b) Px and D2p share 0 files. G2 changed pptx.py, pdf.py and schedule_words.py; it changed none of D2p's.
(c) R-2 is settled (pptx.py:1410, legend :1427). No route serves the deck yet (grep), so Px is its first server. Until Pq, POLARIS²'s page still lists left-off rows: record it.
(d) Stage E lines: Px:139-142, plus the PDF record attached once, `_compare_facts` over every page, the annex heading, the Q-Px1 sentence and item 5. D2p:141-143, plus the WCAG ratios (daylight darker), the DS glyph copied from D2c, and F-2 on a deck page.
