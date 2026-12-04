# B7b-verify — independent adversarial verification of LODESTAR 2.5.0 sub-stage B7b
Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/B7b (detached 1b59ed73; READ-ONLY to me).
Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/B7b-verify/
Builder's notes (TESTIMONY): build/B7b.md ; reviewer's: build/rv746.md
Started 2026-12-04 ~18:0xZ.

## Log (written as I go)

## Check 1 — only owned files changed; baseline == 1b59ed73's src   -> PASS
- `cd wt/B7b && git status --short` -> ` M src/schedule_forensics/lodestar/mpp_bridge.py`, ` M tests/lodestar/test_lodestar_mpp_bridge.py`;
  no untracked; `git status --ignored` adds only caches (.mypy_cache, .ruff_cache, 3x __pycache__). HEAD = 1b59ed73 (detached).
  `git diff --quiet -- lodestar/LODESTAR.pyz` -> unchanged (1,602,626 B). `find docs -name '*.py'` -> none.
- Baseline: `git archive 1b59ed73 src tests/lodestar/test_lodestar_mpp_bridge.py | tar -x -C B7b-verify/base1b59`;
  `diff -r -q -x __pycache__ build/B7b/before/src B7b-verify/base1b59/src` -> IDENTICAL;
  `cmp build/B7b/before/test_lodestar_mpp_bridge.py base1b59/tests/...` -> IDENTICAL.
- #746's product: origin/claude/friendly-franklin-gxzcls = 748d5cbd; origin/main is now 34fdf5a4 (#746 squash-merged);
  `git diff --stat 748d5cbd 34fdf5a4 -- src tests tools` -> empty (same product code). Overlap of #746 (676ee840..748d5cbd)
  with #738 (676ee840..1b59ed73): only docs/STATE/LESSONS-LEARNED.md.

## Check 2 — new tests green on wt (PYTHONPATH proven), red BY NAME on the baseline
- PYTHONPATH proof: `cd wt/B7b && PYTHONPATH=wt/B7b/src python -c "import schedule_forensics..."` -> wt/B7b/src/schedule_forensics/__init__.py,
  .../lodestar/mpp_bridge.py, .../importers/mpp_mpxj.py (bridge has _java_on_path/_passed_over; product at 1b59ed73 has no _passed_over).
- GREEN: `cd wt/B7b && PYTHONPATH=wt/B7b/src python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py -q -p no:cacheprovider -rfEs`
  -> "263 passed in 60.56s" (log B7b-verify/wt-bridge-file.log).
- Which tests are new/changed (AST diff of the test file, probe/testdiff.py, base1b59 vs wt): ADDED 5 tests (+ helpers _asked_about,
  _in_the_working_folder, consts _PLANTS/_RELATIVE/_PASSED_OVER/_JAVA_WAY), CHANGED 2 tests, REMOVED none -> 14 test IDs
  (selected-ids.txt), matching the builder's count.
- RED on baseline: trees/base = checkout-shaped copy of wt (no .git/intake, + Project5.mpp) with mpp_bridge.py = 1b59ed73's (diff -r vs
  git archive: identical src) and the NEW test file; import proven from trees/base/src (no _java_on_path/_passed_over/_WINDOWS).
  `PYTHONPATH=trees/base/src python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py -k "<14>" -rf --tb=short`
  -> "14 failed, 249 deselected in 2.67s" (log B7b-verify/base-red.log). Reasons, by name:
  * never_run[PATH-dot / -empty-first / -empty-last]: "a program in the working folder RAN" {'java': 1}; [PATH-bin] {'bin/java': 1};
    [JAVA_HOME-jdk] {'jdk/bin/java': 1}; [JAVA_HOME-dot] {'bin/java': 1}  -> BEHAVIOURAL (the defect itself).
  * relative_unpinned...[JAVA_HOME|PATH]: (True, ...) != (False, None, ...) -> the relative setting's Java was the answer. BEHAVIOURAL.
  * relative_localappdata[plain|through-dotdot]: reason lacks "Passed over: LOCALAPPDATA (Local)" / "(../Local)". BEHAVIOURAL (naming).
  * walked_in_its_order: java '<cwd>/java' != '<root>/first/java'. BEHAVIOURAL.
  * names_every_setting_passed_over: reason lacks "Passed over: JAVA_HOME (jdk); PATH (bin, an empty entry, .); LOCALAPPDATA (appdata)". BEHAVIOURAL.
  * on_windows_an_answer...: AttributeError no '_WINDOWS'; on_windows_the_settings...: AttributeError no '_passed_over'
    -> red by name but NOT behavioural on the baseline (absent seam): their teeth need mutants on the NEW module (check 3: MV-W1, MV-W2).

## Check 4 (part 1) — my OWN Law-1 probe under Python 3.10.20, from a scratch-built archive
- Archive: trees/pyz = wtcopy w/o intake; `python -I tools/lodestar/build_lodestar.py` -> "wrote lodestar/LODESTAR.pyz (1,608,523 bytes,
  59 members)", `--check` current; bridge member == wt module; cmp == the builder's build/B7b/pyzcheck archive (byte-identical).
  Baseline archive trees/pyzbase (1b59ed73 bridge) -> 1,602,626 B, cmp == the committed 1b59ed73 LODESTAR.pyz (byte-identical).
- Probe: probe310/drive.py (py3.13 driver) + probe310/case.py (py3.10 -I -S, imports the bridge FROM THE ARCHIVE, asserts it).
  One fresh process per case; fresh world per case; cwd = world/wf holding #!/bin/sh stand-ins that append "$0 $*" to a run
  record and answer Java 21; LODESTAR_MPXJ = the vendored converter by full path; variants: bare (_POSIX_ROOT -> empty folder)
  and host (machine's /usr/lib/jvm Java 21). 13 relative cases (the four of #746's review + JAVA_HOME=., ./bin, ../wf/bin,
  ./jdk, literal ~/bin, LOCALAPPDATA=appdata, all-at-once, and R13: working folder DELETED + JAVA_HOME/PATH through ../sib),
  4 twins (the same folder by full path), 1 control.
  * B7b archive (probe310.log): RAN=0 in all 13 relative cases, both variants; bare refusal names each as written
    ("PATH (.)", "PATH (an empty entry)" x2, "PATH (bin)", "JAVA_HOME (jdk)", "JAVA_HOME (.)", "PATH (./bin)", "PATH (../wf/bin)",
    "JAVA_HOME (./jdk)", "PATH (~/bin)", "LOCALAPPDATA (appdata)", all-at-once "JAVA_HOME (jdk); PATH (bin, an empty entry, .);
    LOCALAPPDATA (appdata)", R13 "JAVA_HOME (../sib/jdk); PATH (../sib/bin)" with cwd gone and NOTHING raised); host: machine's
    Java 21 used. Twins RAN=1 and used (8 lines) -> the plant is reachable, the negatives are not vacuous. Control: no naming.
  * SAME probe on the BASELINE archive (probe310-BASE.log): RAN=1 in R1-R10 and R12, both variants (30 RAN lines vs 8);
    R11 RAN=0 (already gated by ebb37133); R13: R10's sentence "JAVA_HOME is set to a relative path (../sib/jdk) ...". -> teeth.
- Kernel watch (independent oracle; strace -f -e trace=%file,execve between marker opens; judge_strace.py counts, in the probed
  Python process, calls naming a RELATIVE path read via AT_FDCWD/no dirfd or a full path at/under the working folder, plus every execve):
  * B7b (judge-b7b.log): bare 13 relative cases + control -> 0 such calls, 0 execve; host relative cases -> only `getcwd(<WF>)`
    (tempfile's candidate list on the first mkdtemp; also in the control) and the execve of /usr/lib/jvm/.../java only.
    Twins: 16-27 calls + execve("<WF>/...java") -> the watch sees it when it happens.
  * BASELINE (judge-base.log): R1-R10, R12: 15-28 calls + execve of the plant, both variants; R13: access("../sib/bin/java") through
    the deleted folder. -> the watch has teeth; B7b closes all of it at the kernel level.

## Check 4 (part 2) — twin with #746's product
- Trees: trees/merged746 = wtcopy + the 14 files of `git diff --name-only 676ee840 748d5cbd -- src tests tools pyproject.toml
  lodestar/README.md`, each written by `git show origin/claude/friendly-franklin-gxzcls:<path>` (each cmp == 748d5cbd);
  B7b's two files untouched. trees/landing = `git archive 8cb974d7` (#738's tip, which merged main 34fdf5a4 = #746 at a3552ba3)
  + B7b's two files: `diff -r` src/tests/tools/pyproject vs merged746 -> IDENTICAL. (#738's tip did not touch B7b's two files
  since 1b59ed73: `git diff --stat 1b59ed73 8cb974d7 -- <the two>` empty -> B7b applies cleanly to the tip.)
- My own cross-check probe/twin_cross.py on merged746 (py3.13, PYTHONPATH=merged746/src, both modules imported from it):
  70,056 POSIX combinations (PATH of 0-3 entries from {., '', bin, ./bin, ../wf/bin, ~/bin, full-empty, full-with-java,
  full-not-executable, /proc/self/cwd}, PATH unset; JAVA_HOME x9; LOCALAPPDATA x7), real files in a scratch world:
  bridge vs product `_passed_over` / `_java_on_path` / the sentence (product's suffix with "the tool" -> "LODESTAR"): 0 differ.
  `_full` vs `_absolute_here`: 20 samples, POSIX and Windows flavour: 0 differ. Windows `_java_on_path` rule (both seams set,
  one stubbed lookup) on 9 answers: 0 differ. TEETH: the same probe with the bridge one-sidedly mutated (MV2 / MV5 / MV14):
  14,868 / 36,540 / 69,012 differences. (log probe/twin_cross.log)
- Extra probe (probe/unset_path_base.py, no pytest): the 2nd half of test_path_is_walked...'s "seen red" claim was never OBSERVED
  by the builder (the test stops at its first assert on 1b59ed73). Checked directly: PATH unset, CS_PATH="bin:<second>",
  defpath=".:<first>": baseline -> java=<W>/cwd/bin/java, RAN "<W>/cwd/bin/java -version"; B7b -> <W>/second/java. Claim HOLDS.
- Other users of the changed code: `grep -rn _java_candidates|_unfollowed|"PATH holds a relative folder"|"JAVA_HOME is set to a
  relative"` over src/tests/tools -> only mpp_bridge.py and its test file (the pins' R10 sentences, unchanged). Host PATH: 16
  entries, all absolute (the real-Java tests are not moved by the walk).

## Check 6 — whole-tree gate in the worktree   -> PASS
- `cd wt/B7b && ruff check .` -> "All checks passed!" (exit 0); `ruff format --check .` -> "1569 files already formatted" (exit 0)
  (ruff 0.16.9; its ignored .ruff_cache was already there from the builder).
- `python -m mypy src/ --cache-dir B7b-verify/mypy_cache` -> "Success: no issues found in 195 source files" (exit 0).
- `bandit -q -r src` -> exit 0; 0 issues (only nosec warnings in web/system.py). (log B7b-verify/bandit.log)
- NIT (reproduced, probe/newline.py, no pytest): a relative setting written with a line break is carried AS WRITTEN into the
  refusal, which then spans 2 lines — JAVA_HOME="jdk\nINJECTED: second line" -> "Passed over: JAVA_HOME (jdk\nINJECTED: second line)";
  PATH="<full>:bin\nX" -> "PATH (bin\nX)". On 1b59ed73 the same settings gave a ONE-line refusal (not named). The bridge's own
  invariant "one line" (test_every_reason_tells_the_operator_both_ways_forward; _one_line_both_ways_and_no_more_of_a_path) is
  thereby breakable by the operator's own environment. Same class PRE-EXISTS for pins (LODESTAR_JAVA="nowhere\nX" -> 2 lines on
  both trees) and the product's naming carries settings verbatim too. Display-only (HTML/JSON-escaped); non-blocking.

## Check 3 — the WIDE campaign: my own mutants of mpp_bridge.py (scratch root trees/mutroot, never the worktree)
Runner mut/run_all.sh: one mutant at a time = pristine module + ONE replacement (asserted to occur exactly once), __pycache__
cleared, WHOLE bridge file `PYTHONPATH=mutroot/src python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py -rfE --tb=line`,
module restored (cmp-checked). Control M0 (unmutated trees/wtcopy, same layout): 263 passed (M0-control.log) -> no layout artifacts.
(defs: mut/mutants.py; per-mutant logs mut/MV<n>.log; summary mut/summary.txt)
| id | rule (load-bearing) | result (killed BY NAME) |
|---|---|---|
| MV1 | PATH '.' let through the walk | KILLED 2: never_run[PATH-dot], walked_in_its_order |
| MV2 | PATH empty entry let through (-> shutil.which("java") bare: searches PATH incl. '.') | KILLED 3: never_run[PATH-an-empty-entry-first], [..-last], walked_in_its_order |
| MV3 | PATH relative folder ('bin', '../x') let through ('.', '' still gated) | KILLED 3: relative_unpinned...[PATH], never_run[PATH-bin], walked_in_its_order |
| MV4 | JAVA_HOME relative 'jdk' let through (not '.', not '../x') | KILLED 1: never_run[JAVA_HOME-jdk] (only that case names it: a precise kill) |
| MV5 | naming: an empty PATH entry not named | KILLED 4: never_run[PATH-an-empty-entry-first/-last], names_every_setting_passed_over, on_windows_the_settings... |
| MV6 | naming: a relative JAVA_HOME not named | KILLED 5: relative_unpinned[JAVA_HOME], never_run[JAVA_HOME-jdk/-dot], names_every..., on_windows_the_settings... |
| MV7 | naming only when no Java found (product's rule; d1 dropped) | KILLED 3: relative_unpinned[JAVA_HOME], [PATH], names_every_setting_passed_over |
| MV8 | twin text: the sentence said with NOTHING passed over | KILLED 1: names_every_setting_passed_over (its twin, first assert) |
| MV9 | twin: a FULL PATH folder that IS the working folder refused too | KILLED 7: never_run[PATH-dot/-empty-first/-empty-last] AT THE TWIN ASSERT (line 2292) + 4 collateral (realpath(os.curdir) with the folder gone: FileNotFoundError) |
| MV10 | Windows answer rule: a rooted, driveless answer taken as full (pre-3.13 isabs) | KILLED 1: on_windows_an_answer... (line 2428: '\\jdk\\bin\\java.EXE' returned) |
| MV11 | Windows naming: PATH split at ':' not os.pathsep | KILLED 1: on_windows_the_settings_passed_over_are_those_with_no_drive_and_root |
| MV12 | d5 dropped: OSError from os.confstr escapes (= the product's except) | KILLED 1: walked_in_its_order (line 2329: OSError [Errno 22] escaped capability()) |
(transparency: two ~1 s `pytest --co` collections on trees/merged746 ran while a mutant's pytest was running — counting only.)
| MV13 | PATH walked in REVERSE order | KILLED 1: walked_in_its_order (line 2318: second's java instead of first's) |
| MV14 | twin text drift in the module ("...Give the full path." -> "...Give the full path!") | KILLED 11: every exact-text test (relative_unpinned x2, relative_localappdata x2, never_run x6, names_every...) |
| MV15 | PATH UNSET: the system default walked without the gate (CS_PATH's relative 'bin' taken) | KILLED 1: walked_in_its_order (line 2333: the PATH-unset/CS_PATH step) |
| MV16 | naming: PATH folders not de-duplicated | KILLED 2: names_every_setting (line 2373), on_windows_the_settings (line 2451: "..., C:rel, bin") |
-> 16/16 killed by name, 0 survivors; mutroot restored (cmp). MV8's kill: line 2364 = names_every_setting's first assert (the twin
   with nothing relative). (MV14's label in mutants.py says 'Give a full path.'; the replacement actually made is 'path.' -> 'path!'.)

### Twin runs on merged746 (= the landing tree's code) — mut/run_merged.sh, mut/merged-summary.txt
- GREEN: `PYTHONPATH=merged746/src pytest tests/lodestar/test_lodestar_mpp_bridge.py tests/importers/test_java_search_roots.py
  tests/importers/test_mpp_capability_probe.py -rfEs` -> "308 passed, 1 skipped" (the skip: Project2.mpp absent from MY scratch
  intake — I copied only Project5.mpp; 263 + 39 + 7 = 309). Consistent with the builder's 302 (= 263 + 39).
- G22 twins alone (-k walk_behind_c6 | install_folders_scanned_are_exactly_the_products | both_bridges_find_the_same_java |
  links_are_followed, -rs): "10 passed, 253 deselected", none skipped.
- ONE-SIDED PRODUCT MUTANTS (importers/mpp_mpxj.py at #746 mutated, the bridge untouched; mut/product_mutants.py):
  | PX1 product's PATH walk lets '.' through        | BRIDGE file incl. 10 G22 twins: 263 PASSED (SURVIVES) | product's own file: 5 failed |
  | PX2 product's sentence 'Give a full path.'      | BRIDGE: 263 PASSED (SURVIVES)                         | product's own: 1 failed      |
  | PX3 product stops naming an empty PATH entry    | BRIDGE: 263 PASSED (SURVIVES)                         | product's own: 1 failed      |
  | PX4 product's JAVA_HOME gate removed            | BRIDGE: 263 PASSED (SURVIVES)                         | product's own: 5 failed      |
  -> DEFECT D1 (test gap, "the twin"): no committed test holds B7b's port to ADR-0556's rule. G22's twins compare FULL-path
     layouts only (_lay_out: SF_JAVA/JAVA_HOME/PATH/portable/user-scope/machine-wide/posix, every one a full path), where B7b
     changes nothing. The hand-off's premise (NEXT-SESSION.md @8cb974d7 ~l.126: "keep G22's twin tests green — once #738 merges
     `main` they compare the bridge with ADR-0556's lookup") is FALSE for the relative rule and the sentence. Not equivalent:
     each PX changes the product's behaviour/sentence while the bridge stays. The builder's 336-combination and my 70,056-
     combination cross-checks are PROBES, not tests. Cannot be committed at 1b59ed73 (the product there has no _passed_over /
     _java_on_path / _absolute_here) — it is owed at carry-in on #738's tip (>= a3552ba3 carries #746): a twin test comparing
     _passed_over, _java_on_path (POSIX real files + the Windows stub), _full vs _absolute_here (both flavours) and the sentence
     (modulo "the tool"/"LODESTAR"), seen red under PX1-PX4.

## Check 5 — tripwire, lockstep, the files that reach the bridge, the scratch-rebuilt archive (mut/run_gate.sh; gate-summary.txt)
- WT tripwire alone: `cd wt/B7b && PYTHONPATH=wt/B7b/src pytest tests/reports/test_record_2_2.py -rfE` -> "22 passed in 3.03s". GREEN.
- WT lockstep: tests/lodestar/test_lodestar_pyz.py -> "2 failed, 34 passed": test_committed_pyz_is_byte_identical_to_a_fresh_build
  ("members that differ: schedule_forensics/lodestar/mpp_bridge.py") and test_members_are_exactly_the_allowlist_and_each_is_its_
  source_verbatim (['schedule_forensics/lodestar/mpp_bridge.py']) — exactly the expected REBUILD NEEDED pair, naming only the bridge.
- WT the files that reach the bridge (not in the builder's gate): tests/lodestar/test_lodestar_server.py + test_lodestar_intake.py
  -> "211 passed in 37.96s", no skips (incl. the 2 real-Java tests through the real route: a real .mpp -> 2126 tasks).
- SCRATCH rebuilt archive trees/pyz (1,608,523 B; == the builder's): test_lodestar_pyz + test_lodestar_py310 (LODESTAR_PYTHON310=
  uv 3.10.20) + tests/ai/test_txlog_law1.py -> "109 passed in 32.89s", no skips (= the builder's 109).
Second batch (mut/run_all2.sh -> mut/summary2.txt; mut/run_all3.sh -> summary3.txt), same runner and root:
| MV17 | naming: the 'PATH is set' guard dropped (`if folders:`) | KILLED 1: names_every_setting — at line 2389, the PATH="" step |
| MV18 | naming: PATH set but EMPTY named ('an empty entry') | KILLED 1: names_every_setting (line 2389) |
| MV19 | naming: a relative LOCALAPPDATA not named | KILLED 4: relative_localappdata[plain, through-dotdot], names_every..., on_windows_the_settings... |
| MV20 | naming: an UNSET PATH (only) named 'PATH (an empty entry)'; PATH='' still not | SURVIVES: 263 passed |
-> MV20 is NOT equivalent (probe/unset_path_naming.py, PATH unset, os.confstr -> one full folder without java, nothing else
   found): B7b's module says nothing about PATH (correct: an unset PATH is the system default); the MV20 module tells the operator
   "Passed over: PATH (an empty entry) — each names a folder by a path that is not a full path…" (false). DEFECT D2 (test gap
   on the naming rule): the PATH-UNSET branch of `if path and folders` is pinned by no test (MV17/MV18 die only on PATH="").
   Shared with the product: the same one-sided mutant of mpp_mpxj._passed_over (PX5) leaves tests/importers/test_java_search_roots.py
   + test_mpp_capability_probe.py at "45 passed, 1 skipped". Low severity (the code is right; nothing pins it). Remedy: one step
   in names_every_setting (delenv PATH, os.confstr -> an empty full folder: only "JAVA_HOME (jdk)" named), seen red under MV20.
TOTAL bridge mutants: 20 — 19 killed by name, 1 survivor (MV20 = D2).

### D1's remedy shown feasible (scratch only: trees/twinfix = merged746 + ONE scratch test appended to ITS copy of the bridge test
file; the worktree untouched; mut/run_twinfix.sh -> mut/twinfix-summary.txt)
- scratch test `test_b7bv_in_a_relative_layout_both_bridges_pass_over_and_name_the_same` [6 layouts: PATH ., '', bin; JAVA_HOME
  jdk, .; LOCALAPPDATA appdata], built on G22's own layout machinery: product `_find_java()` None AND bridge `capability().java`
  None, `_passed_over()` equal and non-empty, the sentence equal modulo "the tool"/"LODESTAR", the plant never run.
- `-k "b7bv or both_bridges_find_the_same_java"`: unmutated "13 passed"; PX1 -> 1 failed ([PATH-.]); PX2 -> 6 failed (all six,
  the sentence); PX3 -> 1 failed ([PATH-'']); PX4 -> 2 failed ([JAVA_HOME-jdk], [JAVA_HOME-.]). Every product drift that survived
  the committed suite is caught BY NAME -> D1 is real and closable at carry-in.

## Extra: Python 3.11 (CI's other test interpreter)
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=trees/wtcopy/src <hotfix's dev311 venv python 3.11.18> -m pytest
  tests/lodestar/test_lodestar_mpp_bridge.py -rfEs` (interpreter used read-only, no bytecode written) -> "263 passed in 61.64s".
- Baseline probe also shows the plant RETURNED (used), not only run: bare AND host variants, R1-R5 -> available=True,
  java=<W>/wf/java | <W>/wf/bin/java | <W>/wf/jdk/bin/java (even with the machine's Java 21 present, the plant came first).

## Worktree state at the end (read-only to me; I ran no git command that writes)
- HEAD still 1b59ed73. The two owned files are now STAGED ("M ", index written 17:57:25Z — not by me: my first `git status` at
  ~17:57Z showed them unstaged " M"; presumably the lead's/harness's carry-in step). Content unchanged: staged blob == worktree
  blob == the blobs in my first `git diff` (bridge 037b5260, test 633a4497); md5 == my pristine copies; file mtimes 17:51:27Z /
  17:42:20Z predate this verification. Ignored caches only (.mypy_cache, .ruff_cache, __pycache__ — pre-existing).

## Builder's claims (TESTIMONY) vs what I re-verified
| claim | verdict |
|---|---|
| JAVA_HOME only when full; POSIX PATH walked folder by folder, full folders only, PATH's order, first hit; Windows bare lookup kept, a non-full answer refused | HOLDS on POSIX (tests, 20 mutants, py3.10 probe, strace); Windows by SIMULATION only (UNVERIFIED by execution, as the builder says) |
| every unpinned refusal names each skipped setting as written, in the product's words | HOLDS (70,056-combination cross-check vs #746: 0 differ; teeth shown). Nits: a line break in a setting splits the one-line refusal; the no-room BridgeError refusal names nothing (no Java's fault; acceptable) |
| defect reproduced first on 1b59ed73 | HOLDS (my own probe: RAN + RETURNED in 11 relative cases incl. my extra ./bin, ../wf/bin, ./jdk, ~/bin) |
| 14 new/changed tests red on the old module, each for its named reason | HOLDS (14 failed); 12 behavioural, 2 by AttributeError (seam absent) — their teeth shown by MV10/MV11 |
| bridge file 263 on the worktree | HOLDS (263; also 263 under 3.11.18) |
| merged tree 302 (bridge + product's Java tests), twins green on both trees | HOLDS (308 + 1 env skip with test_mpp_capability_probe added; G22 twins 10 passed, none skipped) — BUT the twins do not hold B7b's port (D1) |
| 336-combination cross-check: no difference | HOLDS (mine: 70,056, 0 differ) |
| 3 mutants killed by name | consistent (mine: 20, 19 killed, 1 survivor = D2) |
| gate clean (ruff, format 1569, mypy 195, bandit) | HOLDS |
| tripwire 22 | HOLDS (22 passed) |
| only the 2 lockstep tests red | HOLDS (2 failed, both name only mpp_bridge.py) + server/intake 211 passed |
| scratch archive: pyz + py310 + Law-1 ledger 109 | HOLDS (my rebuild byte-identical to the builder's; 109 passed) |
| py3.10 from the archive: no plant ran, refusals named the settings | HOLDS (13 relative cases x 2 variants; R13 with the folder deleted; strace 0 calls) |
| stale docs once B7b lands (ADR-0556 divergence paragraph; HANDOFF.md:176-177, NEXT-SESSION-PROMPT.md:60-61 at 8cb974d7) | HOLDS (read at 8cb974d7) |

## VERDICT: PASS-WITH-ISSUES — the Law-1 fix is correct and proven (reproduced red, closed at the kernel level, py3.10 from the
## archive, 19/20 own mutants killed by name, gate + tripwire green); two TEST GAPS (D1, D2) and nits are owed at carry-in.
- D1 (the twin): no committed test holds B7b's port to ADR-0556's rule — 4 one-sided product mutants (PX1-PX4) leave all 263
  bridge tests (10 G22 twins included) green on the merged/landing code; the hand-off's "once #738 merges main they compare the
  bridge with ADR-0556's lookup" is false. Closable: a scratch twin test (G22's own layout machinery, 6 relative layouts) is green
  on the merged code and red BY NAME under PX1-PX4. Must be added on #738's tip (>= a3552ba3), not at 1b59ed73.
- D2 (naming, PATH unset): MV20 survives — naming an UNSET PATH as "PATH (an empty entry)" (a false sentence, shown by probe) is
  caught by no test; shared with the product (PX5 survives its own Java tests). Code is right; a one-step test is owed.
- NITS: (n1) a relative setting with a line break makes the refusal two lines (bridge's own one-line invariant; same class
  pre-exists for pins and in the product); (n2) 2 of the 14 red-first tests were red by a missing seam, not behaviour (teeth
  shown by MV10/MV11 + the builder's M3); (n3) on Windows a trailing ';' in PATH names "PATH (an empty entry)" on every unpinned
  refusal — d1 extends rv746's product nit to found-but-too-old refusals too; (n4) REBUILD NEEDED (lockstep red by design).
- B11's items in the computed task are out of this verification's scope (B7b only).
