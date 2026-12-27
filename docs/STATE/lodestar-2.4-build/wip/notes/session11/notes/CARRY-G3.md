# CARRY-G3 notes (A177 G3 carry-in) — started 2026-12-07T08:13:05Z, uptime: up 1 minute
Read: LEAD-RULINGS-A177 R-1..R-26, CI-fix.md whole. wt/G3 HEAD 52435142, git-dir .git/worktrees/G3. Pre-status: 14 M + 2 ?? (Px 10 + D2p 6).
MPXJ ref to force: 163d1942030851cae63bbf6cb50e8ed37795bb5a (HEAD installers carry it). version 1.0.313 both. Builder tools/ == HEAD.
## 1 LODESTAR: pre --check stale (exit 1); 'wrote lodestar/LODESTAR.pyz (1,827,945 bytes, 59 members)'; --check 'lodestar/LODESTAR.pyz is current (1,827,945 bytes)' exit 0
## 2 wheel: python -m build --wheel --outdir dist/wheel exit 0 'Successfully built schedule_forensics-1.0.313-py3-none-any.whl' (2,353,708 B). wheel_vs_src.py: 287 files, differ 0, missing 0 PASS; red control vs HEAD src: differ 5 (the 5 src paths) FAIL
## 2b installers (08:13 up 2 min): scratch/CARRY-G3/run_build.py, builder's own build() in-process, mpxj_ref patched. natural mpxj_ref() = 60d75e93 (the shallow boundary again: the worktree --git-dir blind spot, CI-fix finding stands). Printed: "MPXJ pinned to .../163d1942030851cae63bbf6cb50e8ed37795bb5a/tools/mpxj"; "embedded version: 1.0.313 MPXJ_REF: 163d1942030851cae63bbf6cb50e8ed37795bb5a written: 9".
payload_proof.py (copied from CI-fix): 9/9 "outside-payload IDENTICAL to HEAD", "new payload == dist wheel: True", HEAD embeds 08d8cad7853a -> new 75bed316a743 (= sha of dist wheel), payload lines 26091->26153. VERDICT PASS.
Red controls: tier2.sh ref swapped to 60d75e9 -> "DIFFERS ... VERDICT FAIL 1"; HEAD's embedded wheel as the claimed wheel -> "VERDICT FAIL 9".
## 3 round(: src diff 1171 lines; added lines with any 'round(' = 0; bare added 0, removed 0; pattern control on synthetic lines counts 2 of 2 bare (Math.round excluded); per-file bare counts HEAD==G3 for pdf.py/pptx.py/onepager_actions.py (see below)
   pdf.py 0/0, pptx.py 3/3, onepager_actions.py 0/0
## 4 tests (PYTHONPATH=wt/G3/src:wt/G3/tests; schedule_forensics.__file__ = wt/G3/src/schedule_forensics/__init__.py)
- tests/installer (08:14 up 2 min): "72 passed, 3 skipped in 2.79s" (3 = pin 163d194 not dereferenceable in this shallow clone, as CI-fix).
  Red-first in sandbox scratch/CARRY-G3/redtree (G3 src + HEAD's nine installers): lockstep test "embedded wheel is STALE vs source" 1 failed; with the new nine: 1 passed.
- tests/guards (08:14 up 3 min): "493 passed, 2 skipped in 70.93s" (2 = loopback urlparse round-trip skips)
- tests/test_state_docs.py (08:15 up 4 min): "5 passed in 0.14s"; tests/test_standing_rules.py: "7 passed in 1.64s"
- tests/lodestar/test_lodestar_pyz.py (08:16 up 4 min, +tests/lodestar on PYTHONPATH): "36 passed in 16.66s".
  Red-first sandbox scratch/CARRY-G3/redpyz (G3 src/tests + HEAD's pyz): "4 failed, 32 passed" incl. test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim; with the new pyz "2 failed, 34 passed" — the 2 = sandbox lacks .githooks/pre-commit (FileNotFoundError), sandbox-only.
## 5 gate (08:17 up 6 min)
- ruff check . : RED "Found 1 error." B905 zip() without strict= at tests/reports/test_onepager_deck_exports.py:687:66 (Px's NEW test, cmp-equal to wt/Px's; NOT my OWNS — reported, not fixed). ruff 0.16.9.
- ruff format --check . : "1939 files already formatted" exit 0.
- mypy src/: "Success: no issues found in 195 source files" exit 0. bandit -q -r src: exit 0 (nosec warnings only). node --check static/*.js (69 files): exit 0.
- Provenance of the ruff red: line 687 is in the links-annex test added by Px-fix-v2 (07:38Z); Px-fix-v2b's notes stop before a gate run; earlier Px RETURNs' "ruff clean" predate it.
## status after (08:18 up 7 min): before + 10 build products (9 installers + lodestar/LODESTAR.pyz). Ignored only: build/ dist/ src/schedule_forensics.egg-info/ .mypy_cache/ .ruff_cache/.
VERDICT PARTLY: every build product regenerated and proven; the gate has ONE red (ruff B905, Px's test, not my OWNS).
