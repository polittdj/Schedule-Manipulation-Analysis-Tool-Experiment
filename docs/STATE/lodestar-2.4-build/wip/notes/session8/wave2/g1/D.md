# Notes D (builder, sub-stage D: the server's doors) — started 05:40Z 2026-12-05
- worktree $B/wt/D at e5ebd71a (verified `git rev-parse HEAD`), clean.
- import proof: PYTHONPATH=$PWD/src python -c "import schedule_forensics as s; print(s.__file__)" -> .../wt/D/src/schedule_forensics/__init__.py
## done
## red/green pairs
## in progress
- QC-3: reading server.py anchors
## next step
## UNVERIFIED
## QC-3 (time not read) — all on the UNCHANGED worktree e5ebd71a
- A1 p2_get.py reproduced: "cross-site image GET /api/state -> 200 | carries the refusal sentence: True", "analyst's next page still shows the sentence: False". SURVIVES.
- A1b p_nav.py: "N1 cross-site NAVIGATE page /onepager-compare -> 200 | page shows sentence: True | analyst's next page shows it: False". SURVIVES.
- A2 Law-1 census tests/ai/test_txlog_law1.py: server.py's sites = {ThreadingHTTPServer, socketserver.TCPServer}; socket primitives are create_connection.. socket socketpair; constants (SOL_SOCKET, SO_REUSEADDR) are NOT primitives. Plan: `import socket` for constants only, setsockopt on self.socket -> census unchanged (to run in gate).
- A3 TCPServer.server_bind (3.10 + 3.13 sources read via inspect): `if allow_reuse_address: setsockopt(SO_REUSEADDR,1)`; 3.13 adds allow_reuse_port (default False); then bind + getsockname. Plan: allow_reuse_address=False, apply _bind_options(os.name), then call TCPServer.server_bind (keeps stdlib bind). Probe q1: "A3 allow_reuse_address: 1 SO_REUSEADDR on socket: 1", "has _bind_options: False".
- A9 JSON repeated key: q1 "A9 JSON repeated show off,on -> 200 slack: (4, True, False) log grew: 1" — LAST wins, logged. SURVIVES. Form door: parse_qs v[0] (first) — read at server.py:520.
- A10 four routes on EMPTY server all 303 + no-store: q1 "A10 empty /onepager/mapping -> 303 /onepager#lsFields no-store" (+3 alike). So matrix rows need no schedule.
- A12 py310 module shape: py310 fixture + pyz._launch([py310, PYZ, --no-browser, --no-shortcut]) gives (proc, port) — shape ALLOWS the one test.
- A13 grep: no existing test pins a cross-site/same-site GET to 200 -> no pin moves expected.
- Matrix test asserts in a loop (first failure stops): to see EACH of the four rows red by name, cache check becomes a collected list `stale == []` (strengthening, not loosening).
## tests WRITTEN (time not read), not yet run red
- server test file: matrix +4 rows `form /onepager/mapping` etc. + collected `stale == []`; GET section (6+1+6+1+2+1 ids), _TWICE (4 ids), bind 2 tests (end of file).
- one-shot sentence used = refused date window on Compare ("Date window not applied"), schedule-free (probe q2: consumed by /api/state). Not the brief's slack-target refusal: same mechanism (compare msg).
- py310: test_a_second_bind_on_a_running_lodestars_port_is_refused (after test_end_to_end_on_python_3_10).
## RED on unchanged src (time not read)
`PYTHONPATH=$PWD/src python -u -m pytest tests/lodestar/test_lodestar_server.py -q -p no:cacheprovider -k "another_origin or link_from_another or no_fetch_metadata or names_a_field_twice or share_its_port or second_lodestar or security_headers"`
-> "18 failed, 19 passed, 159 deselected": all 6 foreign-GET ids (200 /api/state JSON), static (favicon 200), 6 nav-not-a-page (200 incl. PK / %PDF), 4 twice ids, share_its_port (no _bind_options). GREEN as expected: link_from_another x2, no_fetch_metadata, nav-to-page limit, second_lodestar (Linux control), security_headers (matrix incl. 4 new rows: 303 no-store already).
## BUILT in src/schedule_forensics/lodestar/server.py (time not read)
- PAGE_PATHS (frozenset: "/", "/launch", PAGES routes), _FOREIGN_SITES, _bind_options(os_name), _no_repeat (object_pairs_hook), _Handler._may_get (called from _gate for GET/HEAD), LodestarServer.allow_reuse_address=False + server_bind applies _bind_options(os.name) then TCPServer.server_bind. Docstrings updated (module bullets).
- test fix: os.name patched only inside monkeypatch.context around serve(0), load_assets pre-read (pathlib reads os.name: "cannot instantiate 'WindowsPath'").
- GREEN: same -k command -> "37 passed, 159 deselected in 3.56s"
## next: whole server file, mutants M1-M3, gate files, rebuild, py310, 3.10 probe
## whole server file GREEN (time not read): `PYTHONPATH=$PWD/src python -u -m pytest tests/lodestar/test_lodestar_server.py -q -p no:cacheprovider` -> "196 passed in 36.29s"
## MUTANTS (scratch copies $S/M1..M3, cp of worktree src+tests; same -k as above)
- M1 `_may_get` -> `return site != "cross-site"` (refuse on cross-site alone, no navigation exemption): "12 failed, 5 passed" (-k another_origin|link|no_fetch) — red BY NAME: foreign_get[same-site-image],[same-site-iframe],[same-site-navigate-api-state], static, nav_not_a_page[all 6], nav_to_page_shows_sentence, link_from_another[cross-site].
- M2 object_pairs_hook=None for preview: "1 failed, 36 passed" — FAILED ...names_a_field_twice_is_refused[preview] "(200, ...) == (400, {'error...is repeated'})".
- M3 (one copy, two disjoint edits) a) `_bind_options("nt")` returns the posix set: FAILED test_lodestar_does_not_share_its_port... ("assert [2] == []"); b) a 303 drops Cache-Control: FAILED test_every_response_carries_the_security_headers: stale == ['redirect', 'form /onepager/mapping', 'form /onepager-compare/mapping', 'form /onepager-compare/target', 'form /onepager-compare/slack'] (each of the four named). Collateral: twice[4] red via controls.press KeyError 'cache-control'. "6 failed, 31 passed".
- second_lodestar (Linux control) green under all three — as briefed, never counted as red.
- q3_socket.py probe (mirror of the test's socket half): under M3 'nt-bound socket SO_REUSEADDR: 1'; on the fix '... 0'.
- gate: studio_api + schedule_controls + tests/ai/test_txlog_law1.py -> '140 passed in 15.98s' (census unchanged)
- gate: tests/lodestar/test_lodestar_studio_browser.py -> '55 passed in 51.39s'
- gate: tests/lodestar/test_lodestar_frame_browser.py -> '49 passed in 11.01s' (refused-GET count NOT re-measured as a number)
- static gate: ruff check . "All checks passed!"; ruff format --check . "1691 files already formatted" (after formatting my test file); mypy src/ "Success: no issues found in 195 source files"; bandit exit 0.
## next: rebuild pyz in wt, test_lodestar_pyz.py, py310 module, 3.10 archive probe
- rebuild in wt: "wrote lodestar/LODESTAR.pyz (1,693,284 bytes, 59 members)" (TEST ARTIFACT ONLY; lead rebuilds). test_lodestar_pyz.py "36 passed in 15.29s"; py310 module with LODESTAR_PYTHON310=uv 3.10 "11 passed in 12.36s" (incl. new bind test = Linux control).
- 3.10 probe ($S/probes/p310.py, python3.10 -S, PYTHONPATH=wt/lodestar/LODESTAR.pyz): "cross-site image GET /api/state -> 403 ... refused", "cross-site navigate to a page -> 200", "repeated key -> 400 ... repeated | title now: ''", four forms "-> 303 ... no-store", "SO_REUSEADDR on the served socket (posix): 1 | allow_reuse_address: False".
- tripwire tests/reports/test_record_2_2.py: "22 passed in 2.97s"
## DONE (all IN items 1-5). UNVERIFIED: Windows behaviour of SO_EXCLUSIVEADDRUSE / no SO_REUSEADDR (the py310 test's Windows branch never ran here; it is red-before only by Microsoft's table, not observed); refused-GET count of the two browser files not re-measured as a number; renders none (nothing new on the page).
- (finished; date -u read 05:51:18Z. Earlier times in this file were NOT read and are removed.)
