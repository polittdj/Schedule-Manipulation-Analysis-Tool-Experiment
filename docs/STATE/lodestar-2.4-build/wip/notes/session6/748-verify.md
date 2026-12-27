# 748-verify — independent verification of the staged (uncommitted) merge of main 5b907599 into #748 (tmp-748 @ 36704bc2)

Worktree under test (READ-ONLY to me): /tmp/claude-0/s/860729141718/scratchpad/wt/748
Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/748-verify/
Posture: assume the merge is WRONG until refuted. No edits, no commits in the worktree.

## Progress log (written as I go)
- start: read COMMON-S6.md, 748.md (catch-up agent's notes = testimony).
  git: HEAD 36704bc2, MERGE_HEAD 5b907599, branch tmp-748, 26 staged paths (status --short), nothing else listed.
- 15:50Z worktree index sha256 43222cb5...77cd7 (mtime 15:45:25Z) recorded; re-checked unchanged after my reads. All my git
  reads use GIT_OPTIONAL_LOCKS=0 (git status can otherwise rewrite the index).
- (a) HELD: ls-files -u 0; git diff (unstaged) 0; untracked non-ignored 0; all 2411 index entries stage 0; merge-base
  single = bb33bd23. Conflict-marker scan (py/markers.py, every blob via cat-file --batch, ^<<<<<<<|^=======$|^>>>>>>>|^|||||||):
  INDEX 0 files, 36704bc2 0, 5b907599 0; direct grep over the worktree's tracked files: 0.
- Path classification (py/classify.py, base bb33bd23 / ours 36704bc2 / theirs 5b907599 / staged): 33 paths. Every src/ and
  tests/ path == the side that changed it (byte-equal, modes equal); app.py (both changed) == `git merge-file` clean result
  of base/ours/theirs. Hand-resolved: 5 state docs, 9 installers, pyproject (version line only vs BOTH sides). Ours-only
  but re-edited at the merge: AUDIT-2026-09-23.md, its REPAIR-PLAN, ADR-0558. No path changed by neither side.
- @@ markers: bare-line placeholders in the INDEX = 3, all in #744's material and ALL on main 5b907599 too (pre-existing,
  not introduced): HANDOFF-ARCHIVE:276 @@GATE@@ (main:215), SESSION-LOG:21025 @@LOG-GATE@@ (main:21025), ADR-0555:350
  @@ADR-GATE@@. The @@GATE@@ in HANDOFF/LESSONS/NSP are back-ticked MENTIONS (same as #748's own branch).
- Replica (sandbox) built: build/748-verify/rep = git init + alternates to the shared objects + copy of the shared shallow
  file + index fed from the worktree's ls-files -s; tree 87666318, commit 9c826363 (parents 36704bc2, 5b907599);
  origin/main ref = 5b907599 in the replica. ls-files -s identical; 2411 tracked files byte- and exec-bit-identical to wt.
- (b) presence HELD: side trees exported with git archive (build/748-verify/tree-<sha>, file counts = ls-tree). Collected
  (--collect-only, PYTHONPATH=<tree>/src, import path printed per tree): #748's 3 files on 36704bc2 597 ids; #745/#749's 3
  on 5b907599 594; all 6 on the replica 1191 = the union exactly once 4 time-dependent ids are normalized (the guard file
  builds zips at collection time: DOS seconds byte differs per run, e.g. \x95~ vs \x98~). Added by #748 vs base: 468, by
  #745+#749: 496 -> 0 missing in merged. Base ids absent from merged: 25 = #748's own re-parametrization of
  test_import_path_hardening.py (absent on 36704bc2 too) + the 4 time-dependent ids.
- (b) run HELD: the six files on the replica (PYTHONPATH=rep/src, one process) 15:53-15:54Z:
  "1181 passed, 10 xfailed in 66.77s", exit 0 (10 xfail = 8 strict in test_audit_20260923_imp + 2 strict residual in
  test_xer_encoding:693, both pre-existing on their sides). Baselines: #748's 3 files on tree-36704bc2 "589 passed,
  8 xfailed"; main's 3 on tree-5b907599 "4 failed, 588 passed, 2 xfailed" — the 4 = "fatal: not a git repository"
  (my git-archive export is not a repo; the replica is, and passes them).
- (c) HELD: the merged _parse_upload (app.py 8041-8072) holds #749's `.mpp/.mpt + is_xer_content -> ".xer"` and
  #748's `parse_mspdi_text(decode_mspdi_bytes(data))`; loader's .xml dispatch still -> parse_mspdi (#748's decoder), no
  bypass. MUTANTS (each in a full cp -a copy of the replica, import path printed, one pytest process; py/run_mutant.sh;
  outputs build/748-verify/mutants/*.txt; replica src sha256 re-checked OK after all):
  MX1 xer.py cp1252 fallback errors="replace"        -> 19 failed: test_a_byte_windows_1252_leaves_undefined_is_refused_by_name x10, ...
  MX2 xer.py line-start U+FEFF check removed (#749)   -> 45 failed: test_two_marked_exports_joined_are_refused_by_name x20, test_a_doubled_byte_order_mark_is_refused_by_name x10, ...
  MM1 mspdi.py strict decode -> errors="replace"     -> 31 failed: test_the_decoder_refuses_by_name x5, test_a_file_is_refused_by_name_on_every_route x20, ...
  MA1 app.py #749 re-route disabled (merge region)    -> 42 failed: test_xer_uploaded_under_a_native_name_is_the_xer_doors_schedule x26, ..._refused_with_the_xer_doors_message x16
  MA2 app.py #748 decoder -> old utf-8-sig/replace    -> 78 failed: test_a_task_name_is_read_exactly_on_every_route x10, test_an_upload_named_mspdi_is_decoded_alike, test_a0923_imp_004_..., ...
  ML1 loader.py #749 file-door rule disabled          -> 42 failed: test_xer_at_a_native_path_is_the_xer_doors_schedule x26, ..._refused_... x16
  MM3 mspdi.py parse_mspdi (file door) old decode     -> 61 failed: test_a_file_is_refused_by_name_on_every_route x46, ...
- (d) archive HELD: merged HANDOFF-ARCHIVE == "# HANDOFF archive\n\n" + demote(main 5b907599's HANDOFF section, 60 lines,
  6,679 B) + main's archive body, byte for byte; heading the only changed line; ours' archive == 676ee840's (nothing of
  #748's lost). SESSION-LOG HELD: merged = main's log + #748's original entry verbatim + new "(c)" entry (append-only, clean
  joins). LESSONS HELD: Part VIII heading once; merged = main's file with #748's entry (+ one 5-line "At the merge"
  bullet) inserted directly under the Part VIII heading, above #749's "(b)"; main's and ours' other text intact.
  NSP HELD: exactly the three edits (seventeenth above sixteenth; sixteenth "— MERGED as `5b907599`"; closing 1.0.312);
  main's fifteenth's "When ADR-0556 lands (MS Project XML, branch claude/kind-dirac-rfs1tm)" exists (wrapped) -> #748's
  reading of it is true. HANDOFF: 14,955 B, one "# (prior)" heading, ADR-0559 named (also in SESSION-LOG x4). ADR-0558:
  Ships line + amendment only. AUDIT row/block + repair plan: v1.0.310 -> v1.0.312 only. A0923-IMP-004's own scope is the
  two Python decode sites (mspdi.py file path + upload) -> "FIXED" not an overclaim given the .mpp gap.
- (d) SPOT-CHECKS vs API/tree (gh api, read-only):
  1 #749 merged 2026-12-04T12:47:31Z by polittdj as 5b907599, parent 676ee840, head 68715973 tree 755f9226 == squash tree. TRUE
  2 CI run 47337543717 = "CI" #2118, push, success, updated 14:13:22Z, 9 jobs all success; installer-smoke 47337543715 #883 success. TRUE
  3 #745 merged 09:43:36Z = 676ee840; #744 merged 03:51:43Z = bb33bd23; archive's 3rd section is #744's with bare @@GATE@@. TRUE
  4 #746 @ d81a1732 vs 5b907599 changes mpp_mpxj.py at main lines 40,112,137,147-160,177-181,564,726-727; #748's hunks @70, @1092;
    mpp_mpxj unchanged on main since bb33bd23; nearest 70-40 = 30. TRUE (as of the 15:40Z stamp; #746 head is now 748d5cbd)
  5 engine_version(): bb33bd23 eb38015534c80f37, 36704bc2 1630d3d7e72179d5, 5b907599 2f1a5e9b820daf93, merged e6a619d0c261e892. TRUE
  6 "Re-measured at the merge: ... against main @ 5b907599's src: 427 failed, 162 passed, 8 xfailed ... The record below
    (419/170/8 on bb33bd23) was measured in #748's own container" -> FALSE AS STATED. Measured here (same container), clean
    git-archive trees + the merged tree's 3 test files copied in, import path asserted: main 5b907599 src "419 failed, 170
    passed, 8 xfailed"; bb33bd23 src "419 failed, 170 passed, 8 xfailed"; failing sets identical = #748's own record. The
    catch-up's 427 (its red-on-main.txt) = +9 converter/JVM tests of test_import_path_hardening (its scratch tree had src/
    only, no tools/mpxj beside it at 13:56Z: reproduced — src-only tree: those 9 "9 failed"; full tree: "9 passed") and -1
    census test (it ran from the merged worktree, so the census read the MERGED src by path). Not a container difference.
    Same wrong figure + diagnosis in SESSION-LOG "(c)" ("Re-measured") and ADR-0558's amendment ("Red first, re-measured").
- (e) HELD: 1.0.312 in pyproject + all 9 installers (5/5/7 occurrences per family, as main's 1.0.311); no installer or
  pyproject holds 1.0.310/1.0.311; remaining 1.0.310/1.0.311 strings are history in docs only. Installers: non-payload
  text == main's AND == ours' after normalising the version (all 9); MPXJ pin 163d1942 (= main's); all 9 payloads
  identical; embedded wheel 2,185,637 B (sha256 e64be7a7...) == the catch-up's dist wheel; dist-info Version 1.0.312;
  its 282 schedule_forensics/** members byte-equal the MERGED src, none missing; vs main's src 4 differ (#748's files),
  vs ours' src 3 differ (#745/#749's) -> built from the merged tree. My own `python -m build --wheel` from a copy of the
  replica: 2,185,637 B, same member names, every member byte-identical (incl. dist-info/RECORD).
- (f) part 1: tests/test_state_docs.py tests/test_standing_rules.py tests/installer/test_installers.py on the replica:
  "87 passed in 3.18s" exit 0, no skips (-rs) -> the pin's tree-equality leg ran (pin object present via alternates).
  TEETH (scratch copies, each red by name): T1 append to xer.py -> test_embedded_wheel_is_in_lockstep_with_the_source_tree;
  T2 pyproject 1.0.313 -> test_embedded_wheel_decodes_byte_exact_with_static_assets[ps1|sh|command] +
  test_handoff_top_section_pins_the_current_pyproject_version; T3 HANDOFF ADR-0559 removed -> test_handoff_references_latest_adr;
  T4 second "# (prior)" -> test_handoff_stays_one_pass_readable; T5 SESSION-LOG ADR-0559 removed ->
  test_session_log_references_latest_adr; T6 tier1.ps1 given main's payload -> test_all_families_embed_the_same_wheel +
  test_shared_body_is_identical_across_tiers_no_drift[ps1] (with --assert=plain: 3 s. WITHOUT it pytest's assertion
  rewriting diffs two ~3 MB strings and ran > 5 min (killed at 300 s, and a first attempt ran 10 min) — a pre-existing
  property of that test, not the merge's).
- (f) part 2 on the replica: whole-tree ruff check . exit 0 "All checks passed!" with ruff 0.16.9 AND 0.16.10; ruff format
  --check . exit 0 "1478 files already formatted" (both); python -m mypy src/ exit 0 "Success: no issues found in 190
  source files"; bandit -q -r src exit 0 (nosec warnings only). Teeth on a broken copy: ruff check exit 1 (14 errors),
  format "2 files would be reformatted", mypy "Found 1 error" (all red). Extra: audit doc+tst, intake manifest,
  lodestar pyz: "49 passed, 28 xfailed" exit 0; build_lodestar --check "current (1,275,244 bytes)"; node --check 69/0;
  CI CUI guard (tools/ci_cui_guard.sh 5b907599 pull_request, in a replica copy): 25 paths, clean, exit 0; --self-test
  refused a staged .mpp. Replica `git status` clean after all runs (tests wrote nothing into the tree).
- More HANDOFF sentences checked TRUE: 36704bc2 11/11 check-runs success; #746 d81a1732 parents 81bef00b+5b907599,
  pyproject 1.0.312; ADR-0558 free on main; 25-path guard diff; the census numbers (1,670 files outside the skip
  prefixes on the merged tree + the canary = 1,671 staged; 1,698 = 1,670 + 28 duplicate stage entries) — LESSONS'
  "(1,698 paths for 1,671 files)" counts the canary as a file (nit).
- Item 6 (8-bit MSPDI under .mpp/.mpt) probed independently (py/probe_native2.py, probe_native3.py; Java 21 + the tree's
  tools/mpxj): undeclared windows-1252 under .mpp/.mpt -> READ 'Caf� fa�ade' on merged AND main (both doors):
  TRUE. The catch-up's minimal windows-1252-DECLARED fixture -> READ 'Caf�' under .mpp on both: reproduced. BUT a
  fuller document (tracked tests/fixtures/mspdi/commercial_construction.xml, one task renamed, standalone="yes", comment)
  declaring windows-1252 or ISO-8859-1 under .mpp/.mpt -> REFUSED by MPXJ "could not recognize the file" on merged and
  main. So "'Café façade' in windows-1252 (declared or not) or ISO-8859-1 (declared) ... loads as garbled" is
  document-dependent, not universal (nit: "can load"); the conclusion (ADR-0558's central claim fails under native
  names) stands. My first minimal doc (no Name/CalendarUID) was unrecognized by MPXJ even in UTF-8 (control).

## VERDICT (16:30Z): PASS-WITH-ISSUES — the resolution is right in code, tests, rotation, version and installers;
## one measured claim in three documents is false, plus nits. Worktree untouched (index sha256 43222cb5... unchanged,
## mtime 15:45:25Z; HEAD 36704bc2, MERGE_HEAD 5b907599; same ignored dirs as at start).

DEFECT D1 (documents, fix before or with the next merge): HANDOFF.md 63-66 ("Re-measured at the merge"), SESSION-LOG
"(c)" entry ("Re-measured" bullet) and ADR-0558's amendment ("Red first, re-measured at the merge") say main 5b907599's
src gives "427 failed, 162 passed, 8 xfailed" on #748's three test files, "the same failing set as bb33bd23's in this
container", and that #748's 419/170/8 "was measured in #748's own container". Measured here, same container, complete
trees: main 5b907599 -> 419 failed, 170 passed, 8 xfailed; bb33bd23 -> 419/170/8; failing sets identical = #748's own
record. The 427 is an artifact: the catch-up's scratch tree held src/ only (no tools/mpxj beside it; added 14:03Z for
its probe) -> 9 converter/JVM tests of test_import_path_hardening failed (reproduced: src-only "9 failed", full tree
"9 passed"), and it ran from the merged worktree so the source-reading census read the MERGED src (-1). Correct text:
"419 failed, 170 passed, 8 xfailed — identical to bb33bd23's and to #748's own record".
  Repro: cp -a tree-5b907599 D; cp rep/<3 test files> D/; cd D; PYTHONPATH=D/src pytest -q -p no:cacheprovider <3 files>.

NITS / OBSERVATIONS (not defects of the resolution):
 N1 HANDOFF item 6 (+ SESSION-LOG, NSP, ADR-0558 amendment): "windows-1252 (declared or not) or ISO-8859-1 (declared)
    ... loads as 'Caf� fa�ade'" is document-dependent: a fuller declared document is REFUSED by MPXJ ("could not
    recognize"); undeclared and the catch-up's minimal declared one load garbled. Conclusion stands; say "can load".
 N2 LESSONS bullet "(1,698 paths for 1,671 files)": 1,671 = 1,670 files + the census canary.
 N3 MERGE_MSG = "Merge commit '5b9075...' into tmp-748" + "# Conflicts:" list; git 2.43 `commit --no-edit` KEEPS the
    "# Conflicts:" lines (tested in a throwaway repo) -> commit with an explicit -m naming claude/kind-dirac-rfs1tm.
 N4 Stale since 15:43:32Z (time-stamped, so true when written; owed at the next merge, as 748.md lists): HANDOFF's
    "Open at this merge" table (#747 merged as a4ac3e56; #746 head now 748d5cbd, draft) and "Next" (13:45Z queue).
    PREMISE CONFLICT for the lead: S6-lead.md 15:37Z queue = #747 -> #746 -> #748 with #748 becoming v1.0.313
    (redo version + installers + resolve mpp_mpxj.py after #746); this staged merge, its HANDOFF and 748.md's next-merge
    plan assume #748 lands before #746 at 1.0.312 (#746 renumbers). One of the two must give way.
 N5 PR #748's title still says v1.0.310 (API 16:28Z). mergeable_state dirty (main a4ac3e56 since 15:43:31Z).
 N6 test_all_families_embed_the_same_wheel: when payloads differ, pytest's assertion rewriting diffs two ~3 MB strings
    and runs > 5 min (killed); with --assert=plain it fails in 3 s. Pre-existing test property.
 Pre-existing bare placeholders (on main too, #744's material; #747 now on main corrects the record):
    HANDOFF-ARCHIVE:276 @@GATE@@, SESSION-LOG:21025 @@LOG-GATE@@, ADR-0555:350 @@ADR-GATE@@.

NOT re-run by me: the full suite (catch-up's 1:20:42 run), parity (-m parity), the 3 browser failures' triage.
Kept: build/748-verify/rep (replica, 538 MB) for re-runs; mutants/*.txt; collect/; probe/; py/*.
(cleanup 16:31Z: the git-archive trees, redcheck trees, my wheel and blobs/ were deleted to free disk. D1 repro from
scratch: D=<scratch>/t; mkdir $D; git -C wt/748 archive 5b907599 | tar -x -C $D; cp rep/tests/audit/test_audit_20260923_imp.py
rep/tests/importers/test_import_path_hardening.py rep/tests/importers/test_mspdi_text_encoding.py into $D's same paths;
cd $D; PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$D/src python -m pytest -q -p no:cacheprovider <the 3 files>
-> "419 failed, 170 passed, 8 xfailed" (outputs kept: redcheck-5b907599.txt, redcheck-bb33bd23.txt, *.failed).)
