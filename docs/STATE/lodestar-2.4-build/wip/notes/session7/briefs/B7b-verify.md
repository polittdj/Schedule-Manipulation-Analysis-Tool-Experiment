# Brief — independent verification of B7b (commit b2397474): LODESTAR's .mpp bridge never runs a Java from the working folder

Read $B/COMMON-S7.md first (B=/tmp/claude-0/s/145695053445/scratchpad/build). Your id: `B7b-verify`. Notes: $B/notes/B7b-verify.md. Scratch: $B/scratch/B7b-verify/.
YOUR CHECKOUT (read and run; edit nothing in it): $B/wt/B7b-verify, detached at 0fa9be0a, which contains b2397474.
The change under review: `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment show b2397474 --stat` (src/schedule_forensics/lodestar/mpp_bridge.py, its tests
tests/lodestar/test_lodestar_mpp_bridge.py, the rebuilt archive). The builder's notes: docs/STATE/lodestar-2.4-build/wip/notes/session6/B7b.md. Why it was
built: docs/STATE/lodestar-2.4-build/wip/notes/session6/rv746.md (the review of POLARIS PR #746, ADR-0556, whose probes ran a planted `java` through the
BRIDGE in every relative case). The product's rule is on this tree since `main` was merged in:
src/schedule_forensics/importers/mpp_mpxj.py and docs/adr/0556-*.md. The builder's verifier never finished: you are it.

The claim: JAVA_HOME counts only when it is a full path; on POSIX only PATH's absolute folders are walked; on Windows
an answer that is not absolute is refused; every setting passed over is named in every unpinned refusal ("Passed over:
PATH (.)" ... "Give the full path."); the PINS (LODESTAR_JAVA, SF_JAVA, LODESTAR_MPXJ ...) stay read as written
(ADR-0553); G22's twin tests hold the walk identical in the product and the bridge. Try to REFUTE it by execution:
1. Re-create the planted-java harness (a scratch working folder with stand-ins ./java, ./bin/java, ./jdk/bin/java that
   record every run; one fresh process per case): PATH=., an empty PATH entry first / last / middle, PATH=bin,
   PATH=./bin, PATH unset, PATH='', JAVA_HOME=jdk, JAVA_HOME=., JAVA_HOME=./jdk, JAVA_HOME='' , a relative
   LOCALAPPDATA / ProgramFiles-style setting, a symlink in an absolute PATH folder that points INTO the working
   folder, a working folder that is itself on PATH by its absolute name (that one is allowed: say what happens),
   `~`-prefixed entries, entries with trailing separators, Windows-style entries on POSIX. On the tree: 0 runs of a
   plant in every relative case; on the pristine bridge (`git show 1b59ed73:src/schedule_forensics/lodestar/mpp_bridge.py`
   in a scratch copy): the builder's 6 RAN. Use strace (if present) or the stand-ins' own run records as the oracle —
   the builder found a kernel watch for relative names blind for JAVA_HOME (P7): do not rely on it.
2. The Windows branch cannot run here: READ it against the product's (ADR-0556) line by line, then execute it under
   simulation where honest (os.name / sys.platform patched in a fresh process, ntpath semantics: drive-relative
   `C:java`, rooted-not-absolute `\\java`, UNC, forward slashes). Say exactly what is simulated and what stays
   UNVERIFIED for the operator's own Windows run.
3. Mutants (12+, scratch copies, each must die BY NAME under tests/lodestar/test_lodestar_mpp_bridge.py): the
   JAVA_HOME gate removed; `_full` returning True; the PATH walk taking a relative entry; an empty entry read as the
   working folder; the naming dropped from one refusal; the Windows refusal inverted; a pin gated by mistake (pins
   must stay as written); the twin-text test neutered. A survivor is a test gap: show it non-equivalent by a real run.
4. Regression: the bridge still FINDS and RUNS the real Java here (a real conversion of one small tracked .mpp through
   `convert()` if the vendored tools/mpxj is present: say what ran), under Python 3.13 AND the real 3.10; the
   archive's copy of the bridge is byte-identical to src (`python tools/lodestar/build_lodestar.py --check` in your
   worktree, PYTHONPATH set); tests/lodestar/test_lodestar_mpp_bridge.py and the G22 twin tests green.
5. The refusal texts: no schedule content, no environment VALUE beyond the setting's own text that the operator typed
   (Law 1: is a PATH entry's text something that may be shown? the product shows it — say what the bridge shows).
Verdict PASS / PASS-WITH-ISSUES / FAIL; each defect: id, severity (blocking | gap | note), executed evidence, proposed
fix. Return under 350 words; detail in your notes.
