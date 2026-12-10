# LS-FIX1 RETURN — lane S fixer after verifier 1 (wt/LS @ 1bd831ae)

STATUS: DONE. REBUILD NEEDED. lead_ruling_needed: none.

- Items 1-7 VERIFIED, not rebuilt (one run each): doors 18, restore 11, card 1, tools 13, dates 35, txlog 63. Item 7 had
  already been finished by the 4th builder (R-96).
- F1 (PRODUCT, LAW 1), reproduced first. `restore_payload`: a PRESENT marking that is not exactly `unclassified` is CUI, applied
  and said ("... and marking CUI applied to both pages."). New test_lodestar_lane_s_marking.py (16 tests: the real xlsx form
  route, the record door, 2 controls). RED 14 failed / 2 passed -> GREEN 16.
- T1/T2/T3 (tools test 13 -> 19): a relative-NAMED `rel` PATH folder is planted for every tool; the opener's PATH must drop it;
  an opener that cannot be executed -> False. T4: the banner's kind is pass/status. X1: server.py's two docstrings now name both
  no-metadata senders.
- N1 (R-98): on win32 `open_browser` calls `os.startfile` itself, and OSError -> False (the address is printed); no fallback
  through webbrowser. Simulated only.
- PINS MOVED BY NAME: tests/ai/test_txlog_law1.py `lodestar/__main__.py` += "os.startfile" (seen red first);
  test_windows_and_macos_keep_the_standard_librarys_own_way[win32|darwin] -> test_macos_keeps_... (darwin, same asserts) + the
  new startfile tests.
- MUTANTS (copy): V11b 4 red, V19 1, V16 1, V9 2, F1a 14, F1b 2, F1c 14, N1a 2, N1b 1, N1c 1. All red by name.
- GATE: 33 files; 32 green; pyz 2 lockstep reds. ruff clean; format 2276; mypy 195 clean; bandit rc 0. 3.10: the changed
  modules compile; probe through a copy's archive gives the same answers on 3.10 and 3.13; py310 11 passed.
- NOTE: a JSON record with NO marking key still keeps the session's marking (R-98 says "present"; no writer omits the key).
UNVERIFIED: Windows (N1, item 1), macOS, a real xdg-open, 3.11/3.12.
