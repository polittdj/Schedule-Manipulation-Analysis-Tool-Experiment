# LS-RV1 RETURN — re-verifier after fixer 1, lane S (T = wt/LS @ 1bd831ae). STATUS: PASS. lead_ruling_needed: none.

- (a) Fix diff (pre-fix = V1's mut/tree, byte-checked): session_payload `if "marking" in rec:` (F1); __main__ win32 os.startfile
  itself, OSError -> False (N1); server.py docstrings only (X1); census pin += "os.startfile" by name (R-98); tools 13->19, restore
  +kind assert. No assert deleted or loosened: the win32 param moved to stricter startfile tests (R-98); darwin keeps its asserts.
  Nothing beyond the findings. Writer writes only cui/unclassified and isoformat dates (read + census).
- (b) Mutants (copy): V1's 34 (B10/V18/B14 anchors re-expressed after N1) + 9 of mine on the fix = 43, ALL RED BY NAME.
  V1's survivors: V11b 5, V19 1, V16 1, V9 2.
- (c) F1 reproducer (V1 p7, copy's archive): 'CUI','','Unclassified','cui ' -> marking cui and said; 3.10 == 3.13. GONE.
- (d) Items 1-7 once more: rig 9 PATH shapes MARK none, connect 0; p2 24/24 foreign vectors refused; p4/p5 = V1's NEW; fuzz 53
  records 3.10 == 3.13, no raise; item 7 (R-94) refused by name on both interpreters, window not taken.
- (e) Lane files: txlog 63, card 1, dates 35 (3.10 half ran), doors 18, marking 16, restore 11, tools 19. Gate 38 files: 37 green,
  test_lodestar_pyz 2 = lockstep pair -> REBUILD NEEDED. ruff/format(2276)/mypy(195)/bandit rc 0. 3.10: 6 modules compile;
  py310 11 passed on the copy's archive.
- UNVERIFIED: Windows, macOS, a real xdg-open, Python 3.11/3.12.
- NOTE (carried from fixer): a JSON record with NO marking key keeps the session's marking (R-98 says "present").
