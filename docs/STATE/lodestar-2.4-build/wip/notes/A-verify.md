# A-verify — independent re-verification of stage A's fixes (F-bridge, F-reader)

Started: 2026-12-02 (UTC clock below per step). Model: Opus 5.5. No predecessor (notes file did not exist).
Owns ONLY lodestar/LODESTAR.pyz. Edits no other file; faults are REPORTED with reproducers.

## Plan (steps)
1. Read CONTRACT, STAGE-RULES (done), V.md, F-bridge.md, F-reader.md; git state.
2. Rebuild archive: python tools/lodestar/build_lodestar.py; then --check.
3. Attack F-bridge claims (V-01/G17, V-02/G16, V-03, V-11, G15) with V's reproducers + own.
4. Attack F-reader claims (G14, V-04, V-05/G18, V-06, V-08) with V's reproducers + own.
5. One process at a time: V/parity.py; tests/reports/test_schedule_read.py; tests/reports/test_schedule_slack.py;
   tests/lodestar/test_lodestar_mpp_bridge.py; tests/lodestar/test_lodestar_pyz.py; tests/ai/test_txlog_law1.py;
   tests/test_windowless_subprocess.py; tests/guards.
6. Archive under /root/.local/bin/python3.10 -I -S from an empty folder (capability(): unavailable, nothing run).
7. Return.

## Log
- 03:58Z step 1 DONE: read CONTRACT, STAGE-RULES, V.md, F-bridge.md, F-reader.md. Tree HEAD 358e42a9; `git status`: M mpp_bridge.py only
  (F-bridge's last docstring). Hashes equal the fixers' final hashes: mpp_bridge dcf31f1a, __main__ c82ff84d, schedule_read 27d59d35,
  schedule_slack b702e2c1, bridge test 7e1055b9, read test 50fdb49a, slack test a0cfba1c, txlog a97babd (9a97babd).
- 03:59Z step 2 DONE: archive RED before: `python tools/lodestar/build_lodestar.py --check` -> 'stale', exit 1 (old 7a2fef14, kept at
  A-verify/LODESTAR.pre-rebuild.pyz). Rebuilt: 'wrote lodestar/LODESTAR.pyz (1,371,889 bytes, 57 members)' exit 0; --check -> 'current', exit 0;
  new sha256 241a81a2.... 
