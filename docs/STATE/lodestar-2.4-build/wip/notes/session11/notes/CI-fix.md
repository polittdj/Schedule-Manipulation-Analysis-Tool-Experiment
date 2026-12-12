# CI-fix notes (A177 G2, 2026-12-06)
## 1 RED (G2ci, pristine of my edits): 4 failed, same assertion text as CI log job-145999705245:
- wp8 census: {'round_calls_outside_engine_metrics': (332, 334)}
- ledger: unclassified [('reports/session_payload.py','round(part, 6)',1), ('web/lodestar_schedule.py','round(k / days, 6)',1)]
- ledger diff: At index 0 diff ... (same 2 sites)
- installer: embedded wheel STALE (19 files content drifted)
G2's diff (6 files) adds/removes no round() line (git diff | grep round( -> empty). Tree: 334 outside, 48 files.
## 2 CLASSIFY: no existing family fits (value_dp says 1-4 dp; these are 6 dp; geometry = EMU/pt/colour; tolerance = AI gate).
New family done_part (FAMILIES), 2 ledger rows, report census: 332->334 (48 files), ledgered 374->376 twelve->thirteen, new row round_family_done_part 2.
Tie proof probes scratch/CI-fix/tie.py (days<=3000: 4,498,500 pairs, 1,472 ties, predicate 128|days & 128k/days odd exact, k recovered all) and reader.py (days<=1500: 1,124,250 writer texts all accepted; 704 tie texts refused under half-even AND half-up). Both probes red under mutants (64-predicate: 544 mismatches; int() recovery: 87,077 fails).
Guards green 11 passed; mutants on scratch copies red by name (census 3 vs 2; unknown family; unclassified site).
## 3 INSTALLERS: build 1.0.313 wheel OK. FIRST builder run pinned MPXJ_REF=60d75e9 = the SHALLOW GRAFT BOUNDARY (.git/shallow holds it):
tools/installer/build_installers.py::mpxj_ref reads `git rev-parse --git-dir` (= .git/worktrees/G2ci in a linked worktree) for `shallow`,
not --git-common-dir, so DoD-117's guard is blind in a worktree. Proof script showed outside-payload DIFFERS on 9/9 (only the ref lines).
True last touch (gh api commits?path=tools/mpxj&sha=e3c2e81a): 163d194 (2026-09-15); its tools/mpxj tree ce261eff == HEAD:tools/mpxj.
Rebuilt by the builder's own build() in-process with mpxj_ref -> 163d194 (tools/ not edited). Proof: 9/9 outside IDENTICAL, payload == dist wheel.
Embedded version 1.0.313 both HEAD and new (sha 29846b8bd362 -> 08d8cad7853a). build/ and dist/ left (gitignored).
## 4 ARCHIVE: --check before: stale; rebuilt 1,806,526 B 59 members; --check: current
## 5 GREEN (PYTHONPATH=wt/src:wt/tests, import proven under G2ci): 4 named PASSED; guards+installer+state_docs+standing_rules 577 passed, 5 skipped (3 = pin 163d194 not dereferenceable in this shallow clone).
## 6 WHOLE SUITE started 19:32Z: pytest --cov=schedule_forensics --cov-report=term-missing --cov-fail-under=70 (CI test job), log /tmp/claude-0/s/730620968065/scratchpad/build/scratch/CI-fix/whole.log
- HEAD archive (src tests tools pyproject lodestar installer docs, no 00_REFERENCE_INTAKE) at scratch/CI-fix/head for env-only triage.
## 6 WHOLE SUITE DONE: `= 9 failed, 11265 passed, 15 skipped, 108 xfailed, 30 warnings in 6445.35s (1:47:25) =`; coverage 95.73% (>=70).
Triage:
- G2 src (Pa's closure moves, R-10/R-12), NOT my OWNS, green on HEAD archive (110 passed): test_lodestar_schedule_words.py x4
  (census never reached reports.onepager.build_layout.draw / build_compare_layout.draw; "carries a sheet word and is not typed": _timeline.draw ...)
- env-only, _COMMON-R2 known list: test_pdf_export pdfdetach x2; test_onepager_caption_browser [3],[40] (box_top 495.98 > 496.5).
- env-only, red on HEAD archive the same ([20, 19]), green on CI e3c2e81: test_r10_performance_contract::test_panelkit_click_drives_a_performance_tile[jarvis].
Ruff check/format of the edited test: clean. Untracked-ignored: build/ dist/ .coverage (never commit).
