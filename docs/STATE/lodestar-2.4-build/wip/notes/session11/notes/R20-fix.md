# R20-fix notes (builder for R-20, wt/G2; OWNS tests/reports/test_onepager_deck_layout.py time tests only)
Import printed: schedule_forensics -> wt/G2/src/schedule_forensics/__init__.py (Py 3.13.18). pytest 9.1.1, pytest-cov 7.1.0, coverage 7.18.0.
## RED (as the lead measured)
- 00:24:38 load 0.31 --cov=schedule_forensics --cov-report=:
  LP11 "4 slides in 1.65 s" (pass); stress "8 slides in 11.75 s" -> `assert 11.746308467001654 <= 10.0` FAILED; "1 failed, 1 passed in 24.41s"
- 00:25:06 load 0.50 no cov: LP11 "4 slides in 0.82 s"; stress "8 slides in 4.50 s"; "2 passed in 7.79s"
## How a child gets traced (code read)
- coverage 7.18.0 site-packages/a1_coverage.pth: `if os.getenv("COVERAGE_PROCESS_START") or os.getenv("COVERAGE_PROCESS_CONFIG"): ... coverage.process_startup(slug="pth")`
  coverage/control.py process_startup: config from COVERAGE_PROCESS_CONFIG (":data:"...) or COVERAGE_PROCESS_START, else `return None`.
  coverage/patch.py _patch_subprocess (only with `[run] patch = subprocess`): `os.environ["COVERAGE_PROCESS_CONFIG"] = config.serialize()`. Repo's [tool.coverage.run] sets no patch.
- pytest-cov 7.1.0: engine.py/plugin.py contain NO environ/COV_CORE/subprocess code (grep empty) -> sets nothing.
- pytest-cov 6.3.0 (CI allows pytest-cov>=5,<8; floor pins 5.0.0, known-good 7.1.0), read in a sandbox venv (scratch/R20-fix/venv6):
  pytest-cov.pth: `if 'COV_CORE_SOURCE' in os.environ: from pytest_cov.embed import init; init()`;
  engine.py set_env: `os.environ['COV_CORE_SOURCE'] = ...`, COV_CORE_CONFIG, COV_CORE_DATAFILE, COV_CORE_BRANCH; embed.init starts coverage.Coverage(...) if COV_CORE_DATAFILE.
## Probe (scratch/R20-fix/probe/test_probe_trace.py) — child prints gettrace None / coverage imported
- 7.1.0 --cov: parent CTracer, env cov keys []; child inherited untraced; stripped untraced; +COVERAGE_PROCESS_START traced (gettrace not None, coverage imported).
- 7.1.0 no cov: same three child lines.
- 6.3.0 venv --cov: parent env ['COV_CORE_CONFIG','COV_CORE_DATAFILE','COV_CORE_SOURCE']; child INHERITED **traced** (gettrace_none false, coverage_imported true); STRIPPED untraced; +COVERAGE_PROCESS_START traced.
=> stripping COV_CORE_* and COVERAGE_* stops both mechanisms; it is load-bearing under pytest-cov 5/6, defence under 7.
## Rewrite (tests/reports/test_onepager_deck_layout.py, time tests only; + imports subprocess, sys)
_TIME_RUNS=3, _TRACER_ENV=("COV_CORE_","COVERAGE_"), _CHILD (-c source), _timed_deck(which) [runs IN child: input untimed via
_lp11_session / dp._case+dp.session, per run fresh session + op._em.cache_clear(), gettrace per run, coverage in sys.modules,
sys.monitoring COVERAGE_ID tool, schedule_forensics.__file__], _deck_time(which) [parent: env minus tracer vars, PYTHONPATH =
parent sys.path, sys.executable -c, asserts module == parent's, untraced x3, coverage not imported, monitor None, prints].
LP11 asserts pins (186, four keys), slides [4]*3, min <= 3.0; stress slides [8]*3, min <= 10.0.
## GREEN
- 00:27:41 load 0.07 --cov: lp11 untraced [T,T,T] cov False parent traced True; slides [4,4,4]; 0.733,0.689,0.712 min 0.689; stress [8,8,8] 4.599,4.520,4.514 min 4.514; "2 passed in 24.67s"
- 00:28:06 load 0.39 no cov: lp11 0.772,0.703,0.696 min 0.696; stress 4.309,4.245,4.243 min 4.243; "2 passed in 20.56s"
- pytest-cov 6.3.0 venv --cov (00:30:55): lp11 min 0.706; stress min 4.432; untraced; "2 passed in 24.33s"
- whole file --cov (00:31:55 load 0.63): lp11 min 0.836, stress min 4.237; "23 passed in 543.68s"
- ruff check . "All checks passed!"; ruff format --check . "1854 files already formatted"; test_record_2_2 "22 passed in 2.02s"
## TWINS (scratch copies under scratch/R20-fix/tw_*)
- tw_bound 0.001 (no cov): `assert 0.6901958779999404 <= 0.001` and `assert 4.306076788998325 <= 0.001`; "2 failed"
- tw_sleep4 src (build_deck sleep(4)), --cov: lp11 4.744,4.763,4.740 -> `assert 4.7403667559992755 <= 3.0` FAILED test_the_deck_time_on_a_big_schedule
- tw_sleep11 src, --cov: stress 15.513,16.576,15.350 -> `assert 15.349959970997588 <= 10.0` FAILED test_the_deck_time_on_a_stress_list
- tw_nostrip (env = dict(os.environ)) under pytest-cov 6.3.0 --cov: child untraced [F,F,F], coverage True, times 1.705.. -> `assert [False, False, False] == [True, True, True]` FAILED big_schedule; real (strip) same venv green.
- tw_nostrip under 7.1.0 with COVERAGE_PROCESS_START set: same red; real (strip) "1 passed".
Note: --cov runs write wt/G2/.coverage (gitignored, .gitignore:85).
