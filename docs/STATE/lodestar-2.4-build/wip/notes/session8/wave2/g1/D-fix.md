# D-fix notes (fixer of sub-stage D), started 06:32Z
- task: DV-1 [gap] M8 (posix server_bind sets no option) survives. Fix: pin POSIX SO_REUSEADDR==1 + restart-on-same-port.
- in progress: reproduce
- reproduced 06:34Z: verifier's -k run under M8 "37 passed, 159 deselected in 3.52s"; p_restart under M8 "SO_REUSEADDR: 0", restart NONDETERMINISTIC (4/5 OSError 98, 1/5 bound True: whoever closes first holds TIME_WAIT) -> my test makes the SERVER close first (HTTP/1.0 raw_exchange reads to EOF).
- added tests/lodestar/test_lodestar_server.py::test_a_quit_lodestar_gets_its_port_back_at_once_on_posix (posix: SO_REUSEADDR==1, GET /launch 200, shutdown, serve(port) binds same port; nt: SO_REUSEADDR==0)
- red under M8 (copy /tmp/claude-0/s/422178489013/scratchpad/build/scratch/D-fix/m8): "assert 0 == 1" / "1 failed, 196 deselected"; restart half alone (assert removed in the copy): 8/8 "OSError: [Errno 98] Address already in use"
- green on wt 8/8 "1 passed, 196 deselected". Gate 06:36Z: server file "197 passed in 35.80s"; studio_api+schedule_controls "77 passed in 9.60s"; studio_browser "55 passed in 50.30s"; frame_browser "49 passed in 11.51s"; ruff "All checks passed!"; format "1691 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0; build_lodestar --check "lodestar/LODESTAR.pyz is current (1,693,284 bytes)" (only a test file changed: no rebuild).
- UNVERIFIED: the nt branch of the new test (runs only on Windows; CI's windows job runs test_lodestar_py310.py, not necessarily this file). 3.10 archive probe not re-run (no archive member changed).
- DONE.
