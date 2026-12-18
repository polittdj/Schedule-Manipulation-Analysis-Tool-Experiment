# LX-RV2 RETURN (re-verifier after fixer 2, lane X): PASS. REBUILD NEEDED (from the lane's earlier src edits, not from this fix)
Written 2026-12-11 01:26Z. I edited no tracked file. Scratch: build/scratch/LX-RV2/. Notes: notes/LX-RV2.md.
(a) Fixer 2's diff (unstaged, 3 test files): test_lodestar_frame_browser.py changes only a comment and a docstring. The other two
    modules only gain lines. No assert was deleted or loosened, no pin moved, no src file touched.
(b) Verifier 2's 26 mutants, re-aimed to my copy (`diff -rq` clean after each): 26 of 26 RED BY NAME. The two that survived
    verifier 2, W1a and W1b, are now red by `test_workbook_marking_per_request.py::test_every_workbook_route_follows_post_settings`.
    My three extra mutants are red by the same test: R1 (a new workbook route that skips `_export_response`), R2 (only the drill
    routes under-mark) and R3 (only the what-if routes keep the defect). T-X1 reverts: the tour, lodestar/README.md and README.md
    are each red by `test_the_shipped_sentences_say_the_workbook_follows_the_marking`. The switch title is red by
    `test_the_marking_switch_says_page_and_powerpoint[cui/unclassified]`.
(c) Verifier 2 had no PRODUCT findings, so there was no PRODUCT reproducer to re-run.
(d) I re-ran the original defect with my own probes:
    - LODESTAR archive under python3.10 -I, with an openpyxl-written list. On PRE, an UNCLASSIFIED session gives ADR-0113 on all
      three workbooks (the defect). On POST, every sheet's header and footer has the Unclassified sentence.
    - POLARIS, using analysis, trend and the template: the same result before and after.
    - CUI workbooks are byte-identical between pre and post in both programs.
    - The .docx says CUI in both markings (item 4; recorded, not this lane's).
(e) Gate:
    - workbook_marking 12, per_request 3, frame_browser 49, test_exports 17, record_2_2 22, deck_exports 30, export_endpoints 7 and
      py310 11 all pass.
    - test_lodestar_pyz has 2 lockstep reds, which are expected.
    - ruff, format, mypy and bandit all exit 0. The 3.10 probe is OK.
STILL OPEN BY RULING R-108 (not this fix's): X2 (the toast, in lane S's file) and J1 (the join test at carry-in).
UNVERIFIED: real Excel and Windows; the operator's own .mpp; LibreOffice print (V2's result is carried, I did not re-run it).
lead_ruling_needed: none.
