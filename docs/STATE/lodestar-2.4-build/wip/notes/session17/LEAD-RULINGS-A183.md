# LEAD-RULINGS-A183 — session 17 (lead A183, Opus 5.5, Ultracode on), 2026-12-11 UTC. Wins over every brief of this session.
(R-1 … R-136 of A176 … A182 stand except where this says otherwise. Times are UTC.)

## R-137 (~15:55Z) — session 17's ground: a NEW container; what was measured at its start
- `get_session`: model claude-opus-5-5, effort high, ultracode ON, `context_usage.max_tokens` 1,000,000.
- FABLE IS SPENT until 2026-12-17 05:00Z (R-128): EVERY agent is Opus 5.5 (Sonnet for chores). ADR-0564's Fable verifier is
  NOT met on any step of this session; each ADR says so in words.
- THE TREES: S = `/tmp/claude-0/s/802787920585/scratchpad`, B = `$S/build`. `/tmp/claude-0/s/194192913051/scratchpad` and
  `/tmp/claude-0/s/563901153162/scratchpad` are SYMLINKS to the new S, so an old path in a note resolves to THIS tree (whose
  scratch is EMPTY: every earlier agent's probes, mutants and logs are GONE — re-create from a description or say NOT RE-RUN).
  `wt/b738` = #738's head daee665 (detached). `wt/HOT` = main a6e81648 + `wip/HOT-unstaged.patch` + `wip/HOT-untracked.patch`
  (applied clean; 7 tracked files + the new `tests/guards/test_print_marking_ci_wiring.py`). Main is still a6e81648.
- Playwright re-pinned to 1.63.0; `chrome_kwargs()` launches chromium-headless-shell 158.0.8127.88. Java 21, Python 3.10.20 (uv).
- CI: #2239 on 2cd680cd was CANCELLED (superseded by the notes pushes); CI #2245 on daee665 (#738's head) IN PROGRESS at ~15:50Z;
  installer-smoke #954 on daee665 success. #738 `mergeable_state` "blocked" (draft, checks running).
- `claude/gallant-carson-8qzjsc` does NOT exist on the remote (ls-remote empty): the lead creates it from main at push time.
- THE OPERATOR'S OWN FILE is NOT in this container (R-101 / R-126 apply again): anything on it is UNVERIFIED this session
  until this file says it is back. The committed twin `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` is what an agent runs;
  C' on the twin unshades 5540, 5541, 5543, 6997 (R-121's built-archive reading).

## R-138 (~15:55Z) — THE OPERATOR'S JAVA (their screenshot, ~15:45Z): `java -version` = Temurin 11.0.18; `where.exe java` =
## `C:\Program Files (x86)\java\jdk-11.0.18.10-hotspot\bin\java.exe` THEN `C:\Program Files\Zulu\zulu-22\bin\java.exe`
- READ in #738's `mpp_bridge._java_for` / `_java_candidates`: JAVA_HOME (11, refused) -> PATH gives ONE candidate, the first
  (the same 11, de-duplicated by realpath) -> portable jre folders -> the install roots, `C:\Program Files\Zulu` among them
  (`_WINDOWS_JAVA_ROOTS`), glob `*/bin/java.exe` -> zulu-22 asked -> 22 >= MIN_JAVA 17 -> USED.
- MEASURED by simulation (fake java programs printing the two banners; the roots re-pointed at a scratch folder; `python -I`):
  WITH the Zulu root -> available, java = the zulu-22 program; WITHOUT it -> refused, "Java 11 was found at …; the .mpp
  converter needs Java 17 or newer" (red / green). UNVERIFIED: Windows' own PATH lookup (`shutil.which` on win32) and the real
  `os.path.realpath` there — only their machine shows it. So the next TEST bundle WITH its mpxj folder should convert with Zulu 22.

## R-139 (16:24Z; first written "~16:35Z" from memory, corrected from date -u) — lane CONV: DESIGN-v2 RULED (Q1-Q13). Build (iv): the strict sha256 pin + naming the converter
- Read by the lead: CONV-DESIGN-v2.md WHOLE (and the returns of CONV-D, CONV-A, CONV-F). The attack re-measured the census with
  its own code (July converter: TPD in 0 of 29 .mpp, its XML == the vendored XML minus TPD on 29 of 29; 170 bars shaded silently
  across the committed population); none of the 14 premises fell in a way that reopens the choice; P3 fell AS WORDED (loud only).
- Q1 YES (build (iv), §3 D1-D5). Q2 YES. Q3a YES. Q3b YES (order kept; L5 named; T10 pins it). Q4 YES (literals + lockstep).
  Q5 YES, with the STOP: the builder MAPS first (every writer, the record, doc.notes, every repr, `asdict(CompareDoc)`,
  `compare_json`) and STOPS if any reaches the new field, or if OnePagerDoc itself must change.
  Q6 YES: the restore route is its own small item AFTER CONV (a page-only sentence when a restored record carries done parts);
  the operator is told NOW to discard any deck / record made by the 2026-12-11 TEST build.
  Q7 YES (defer; recorded with R-84 (4)). Q9 NO. Q10 NO (named limit (c)). Q11 YES (README limit (d); the operator asked one line).
  Q12 YES (POLARIS backlog with Q8). Q13 YES (named limit).
  Q8 YES, AND RAISED: the operator is told NOW, plainly, that the POLARIS copy in AppData\Local\ScheduleForensics holds the July
  converter, which writes no work records, and that what POLARIS's own figures show with it is UNMEASURED; which POLARIS their
  desktop icon runs is asked (R-135: 1.0.294 "runs from elsewhere" is the lead's reading of their answer, not measured).
  POLARIS's fix is its own item from main after 2.5.0 — unless the operator says that copy is the one they use for real work:
  then the lead re-rules its priority.
- THE BUILD CHAIN (lanes/CONV.md "BUILD ROUND"): builder CONV-B (Opus) in `$B/wt/CONV` (detached at daee665) -> first verifier
  CONV-V1 (Opus; ADR-0564's Fable first verifier NOT met: Fable spent until 2026-12-17 05:00Z — the ADR says so). The lead rules
  V1's findings before the fix. A NUMBERS / LAW 2 lane: its second verifier is owed after loop 1 (Opus unless Fable is back).

## R-140 (16:48Z) — the hotfix close-out: HOT-CLOSE DONE; HOT-CLOSE-REVIEW's F1 (a flaky LAW 1 wiring test) FIXED BY THE LEAD, test-only
- F1 REPRODUCED by the lead: `test_the_print_job_fails_unless_enough_tests_passed` failed 5 of 6 runs on T. Mechanism (the reviewer's,
  confirmed): `_pytest_output` wrote range(211) then range(210) to ONE module name, one size, one mtime second -> Python reused the
  cached bytecode -> the 210 run reported "211 passed". FIX (no assert changed): a fresh `tempfile.mkdtemp` folder per call and
  PYTHONDONTWRITEBYTECODE=1. After: 10 of 10 green; the file 10 passed. TEETH re-run in copies of ci.yml, each red BY NAME:
  floor block removed / floor 210 -> `…fails_unless_enough_tests_passed`; skip grep removed -> `…a_skipped_print_run_fails_the_job`
  + `…skip_check_matches_pytests_own_skip_report`; this job's pipefail removed -> `…a_skipped_print_run_fails_the_job`; base green.
- NOTE fixed: ADR-0568's two short paths written whole; its "no match" claim re-checked on a6e81648 and #738 (0 and 0).
- Gate on T: ruff clean, format 1488, state_docs 5, standing_rules 7, wiring 10, precommit 179, tst 3p/9xf, installers 75,
  version_chip 4; print modules 211 passed (CLOSE and REVIEW each). Committed on claude/gallant-carson-8qzjsc (new, from main).

## R-142 (17:00Z) — THE OPERATOR's three answers (typed ~17:00Z): LODESTAR is the priority; POLARIS's converter fix waits
- Their words: "1. I am in the process of developing it but have paused to focus on Lodestar at the moment. Lodestar is the
  priority right now. 2. Not to date but I may someday. 3. I won't delete them but you can if you recommend it depending on
  where the files reside. If you can't do it then I have a version of claude desktop that is NASA approved on my machine that
  can. In that case just write me the prompt and I will have it do it."
- (1) R-139 Q8's "raised" branch does NOT fire: POLARIS is not in production use; its converter hole (M5) and setup.sh's build
  (Q12) stay ONE POLARIS item from main AFTER 2.5.0. Recorded for its ADR: the installed copy in AppData\Local\ScheduleForensics
  runs the July converter; any POLARIS figure made with it is suspect until measured.
- (2) MPP8/9/12 (MS Project 2007 and older): none loaded to date. README limit (d) stays; a backlog line (measure an old-format
  .mpp's TimephasedData before anyone relies on one), no build now.
- (3) The TEST-build decks / records live on THEIR machine (no machine is attached to this session): the lead RECOMMENDS moving
  them to the Recycle Bin (reversible), and writes the prompt for their Claude Desktop: FIND (by date 2026-12-11 and type —
  no export carries a build identity, R-131), LIST, ASK, then move to the Recycle Bin only what they confirm.

## R-141 (17:02Z; the CI failure read ~16:57Z) — #759's first `print-marking` run RED: 2 failed, 209 passed on Chrome for Testing 160 — two TWINS over-pinned Chromium 158
- The job's log (job 150138627863): Playwright 1.66.0 (pyproject leaves it unpinned) installed Chrome for Testing 160.0.8195.19.
  FAILED: `test_mutation_the_scanline_blanks_every_jarvis_sheet_by_name` (the mutant blanked sheets 1,3-9,11,12,14-22,24 of 25,
  not all 25) and `test_mutation_the_bars_in_the_flow_go_red_by_name` (sheet 1's TOP also missing on the mutant). EVERY positive
  witness PASSED on 160 (0 skipped). Each twin failed at its FIRST assert: its later asserts were NOT reached on 160 (UNVERIFIED there).
- RULED: keep the job on whatever Chromium Playwright resolves (it watches the browser users will get); make the two twins
  browser-independent, keeping their teeth: the scanline twin must name sheet 1 AND a later sheet, every fault a real sheet; the
  bars twin's missing set must be ⊇ main's defect and ⊆ it plus (1, top). Not pinning Playwright: a pin would hide Chrome drift.
- MEASURED (Chromium 158 here, copies of src/tests): base 2 passed; m1 (blank check reads only sheet 1) scanline twin RED by name;
  m2 (blank check reports nothing) scanline twin RED; m3 (twin faults kept for sheet 1 only) bars twin RED. The 160 fault sets in
  the log satisfy the new asserts (checked by reading the log's lists against them). ADR-0568 gains the 160 sentence.

## R-143 (17:41Z) — lane CONV: CONV-B DONE; CONV-V1 (Opus) HELD the design by its own code; its findings ruled
- HELD (V1's own driver): the REAL July class (42d92dc9, 1a2c05dc…) in the install root shades 6997/5541/5540/5543 silently on
  daee665 and is refused BY NAME on T; ours in the same place: unshaded + notice + card names db634566; census 5340/166/4, 0 of 72
  differ, 3.10 == 3.13; splits 243 passed 0 skipped; 8 exports / JSON blocks carry no path or hash; M1-M15 and V1a-V8 red by name.
- F1 (PRODUCT, Windows simulated): two lib names on ONE normcase key -> one never hashed, folder judged ours. FIX: any second
  name on one key is a difference (not ours). Red first on V1's probe (scratch/CONV-V1/probe/normcase.py); a mutant red BY NAME.
- F2 (TEETH): FIX — a test that swaps EACH of the 25 pinned files in turn (parametrized by name), each judged not ours; V1b
  (the MPXJ jar not hashed) red BY NAME.
- X1 (TEXT): FIX — one fix sentence on the passed-over refusal (not the old _MPXJ_WAY's pin invitation beside it); the start
  line without the stutter. Pin the words.
- N2: the archive-child parse (fixture move) TIGHTENED — the exact number of converter lines the child prints (one per
  conversion it runs), never "0..N"; listed as a moved pin with its reason. N4: T12 gets a red mutant (the bridge taking a
  non-zero converter exit as success) or the fixer shows why none can exist. N1 (window 251-289 ms), N3 (/api/state + banner carry
  paths, page only, as refusals did before), N5 (a loop link under classes: harmless): ACCEPTED, named in the ADR.
- THE 5 BROWSER FILES no one ran (deck, frame, page_space, progress, schedule_page browser tests): the re-verifier RUNS them.
- CHAIN: CONV-FIX1 (Opus; src) -> CONV-RV1 (Opus; the fix's diff + the lane's LAW 1 / LAW 2 guards against V1's mutants + the 5
  browser files) -> CONV-V2 (the SECOND verifier, Opus: Fable spent until 2026-12-17 05:00Z — ADR-0564 not met, said in the ADR).

## R-144 (18:46Z) — #759 all 12 checks GREEN on f00e225; the independent review of R-140 / R-141 (Opus, fresh): R-140 CLEAN; R-141's scanline twin WEAKENED — fixed
- Review: R-140's flake reproduced 5 of 5 with the old helper; new 7 of 7 green; ci.yml mutants red by name. R-141: F1 — the
  loosened scanline twin let a checker reading only sheets[:-1], the first half, or the first 3 sheets PASS (the old exact
  assert caught each). The lead's error, recorded: "sheet 1 and a later sheet" was not the twin's claim (every sheet is read).
  F2 (bars twin: the asserts after the first not run on 160) MOOT: CI's print-marking on f00e225 ran the whole test GREEN on 160.
- RULED and DONE: on Chromium 158 (where measured) the scanline twin is EXACT again; on any other Chromium a stated bound (sheet 1;
  >= 3/4 of the sheets; one of the last two; every fault a real sheet). On 158 here: base green; dropLast / firstHalf / first3
  RED BY NAME. The bound against the CI 160 set: passes; firstHalf / first3 / sheets-1-2 RED; dropLast PASSES on 160 (sheet 25
  is never flagged there: no assert can see it) — said in ADR-0568. Module 89 passed. ADR-0568's "browser-independent" corrected.

## R-145 (19:04Z) — THE OPERATOR: "Do whatever you recommend doing" — to the lead's question "squash-merge #759 into main once CI is green on a8311e8?"
- The lead's recommendation was YES, so it is ruled: when every check on #759's head is green, its base is main's tip, and nothing
  new is red, the lead marks #759 ready and SQUASH-MERGES it (ADR-0564), then merges main into #738 (merge commit; never a rebase)
  once #738's CI #2245 has finished. Scope: #759 only — no other pull request is merged on this answer.
- After the merge: the operator's POLARIS print workaround is retired in the hand-off; LESSONS / ADR say the second verifier and
  the close-out review ran on Opus.

## R-146 (19:15Z) — lane CONV loop 1 CLOSED (FIX1 DONE, RV1 PASS); the SECOND verifier (CONV-V2, Opus — Fable spent): 0 PRODUCT; ruled
- HELD (V2's own HTTP driver, the archive built from T, python3.10 -I, a java shim logging every JVM): base daee665 runs July
  silently (9 Done parts); T + mpxj/ beside names db634566 on start line / card / Compare slot / console, notice = the four, no
  export or JSON leak, a restore names nothing; T without mpxj/ refuses by name with 0 JVM starts; P1-P11: no silent route.
- RV1: 34 mutants red except MF1b (equivalent) and RV3 (no effect); census 5340/166/4, 0 of 72 differ vs daee665, 3.10 == 3.13,
  29 of 29 conversions by db634566; the 5 browser files green (schedule_page: one timeout under load, green alone).
- TEETH-1 (W14c: a HIDDEN lib jar skipped by the identity — Java loads it) and TEETH-2 (W24: a non-.class file under classes
  skipped): LAW 2 guard survivors -> FIX2 now: tests that make each "not ours", each mutant red BY NAME.
- TEXT-1: FIX THE CODE — a final refusal that follows passed-over folders NAMES them too (the STOP case included), as D2 and the
  docstrings say. RV1's note: the F1 sentence must not call our correctly spelled jar "extra" — name both spellings.
- W44: pin `_console`'s non-UTF-8 fallback (a cp437 stream test); `_say`'s fallback maps "…" to "...". Cosmetic, tests + one map.
- README :486 (SF_MPXJ_HOME advice: pointed at POLARIS's July folder it now refuses every .mpp): the lead's close-out edit.
- CHAIN: CONV-FIX2 (Opus) -> CONV-RV2 (Opus; the diff + every earlier mutant + V2's W14c / W24 / W44 + the census + the 3.10
  built-archive user path, once). Then the carry-in to #738 (after #759 merges and main is merged in).

## R-147 (20:32Z) — lane CONV loop 2: FIX2 built R-146 (its own gate cut off by the harness; RV2 ran it: all green); RV2 REOPEN on X3 only — FIXED by the lead (tests only)
- RV2 (Opus): FIX2's diff only R-146; 48 mutants + M9: all red except MF1b / RV3 (equivalent); census 5340/166/4, 0 of 72 vs
  daee665, 3.10 == 3.13 0 of 72; the 3.10 user path (named with mpxj/ beside; refused by name, 0 JVM without); gate green
  (pin 56, bridge 263, intake 38, server 197, splits 243 0 skipped, ruff / format / mypy / bandit clean; pyz: REBUILD NEEDED).
- X3 (TEETH, LAW 2 guard): a check that judged non-.class files under classes only in META-INF survived; the JVM reads
  classes/org/mpxj/mspdi/schema/jaxb.properties on every conversion (it picks the JAXB factory that writes the MSPDI). DONE by the
  lead: T6 case "a resource in a package". X1 (a STOP list naming only the first passed-over folder survived): DONE, a test with
  two passed-over folders (beside as mpxj/ and tools/mpxj/). X2 (a hidden entry under classes skipped): ACCEPTED as a NOTE (no JVM
  lookup uses a hidden name, RV2 measured).
- PROOF: pin file 58 passed on T. In copies: control 9 failed / 49 passed (copy-environment reds, the same 9 RV2 saw); X1 mutant =
  the 9 + `…names_every_converter_passed_over`; X3 mutant = the 9 + `…not_ours[a resource in a package]`: each red BY NAME.
- LANE CONV LOOPS CLOSED. README / ADR sentences (DESIGN-v2 §6, R-139's limits, README :486 SF_MPXJ_HOME) go to stage F with the
  other named limits. CARRY-IN next: onto #738's head 2df26c0, archive + wheel + installers rebuilt, an independent carry-in
  review and a built-archive probe before the commit.

## R-148 (20:33Z) — the Codex review of #759 (started 20:01:45Z, seconds before the merge): COMPLETED 20:06:26Z on a8311e8 with NO findings
- Read by the lead: its summary comment "Code Review ✅ Completed" on a8311e8; 0 review comments; 0 reviews. Nothing to fix on main.
- LESSON (stage F): marking a PR ready starts the Codex bot; the lead merged before it finished. Wait for it (≈5 min) next time.

## R-149 (21:41Z) — #738's browser job RED on 019c7e4: 32 deck print tests — the MERGE of main (the hotfix's rule B) meets #738's deck strips. A JOIN fix
- CI (job 150288189294, CfT 160): 32 failed / 1520 passed, all at tests/web/test_onepager_deck_browser.py:580 —
  `paper["inks"] == paper["banners"]`: the deck sheet's strips print white on the theme's colour (80,43,133 / 0,122,51) while
  the page's banners now print black on white. MEASURED by the lead on Chromium 158 here: the same tests 9 FAILED on the merged
  tree (019c7e4) and 9 PASSED on the pre-merge tree (daee665 + CONV): the merge, not the browser, not CONV.
- MECHANISM (read): main's rule B (ADR-0568) `body>.cui-banner{…color:#000!important;background:#fff!important}` in print; the
  deck strips are `.cui-banner.cui.op-print-mark` INSIDE each sheet (not body's children) with print-color-adjust:exact —
  legible today (the ground prints), but no longer in the page banner's ink. The deck test file exists only on #738, so main's
  green browser job never ran it, and the trial merge (HOT-CLOSE, R-104) printed the deck but did not run this file.
- RULED (a): on paper the deck's strips carry the SAME marking ink as the page's banners — black on white, every theme, with or
  without Background graphics — from ONE source (no second copy of the colours). Not (b) (re-pin the test to the theme ink): that
  moves a LAW 1 print guard to fit the code. Screen unchanged. The test's assertion stays as it is.
- LESSON (stage F): a trial merge runs BOTH sides' print / browser test files, not only the merging side's; "printed and looked
  pixel-equal" is a claim about the pages looked at.

## R-150 (21:52Z) — #738's floor job: ONE failure, a PRE-EXISTING race in a test helper (not CONV, not the merge); fixed test-only
- `tests/lodestar/test_lodestar_mpp_bridge.py::test_stop_ends_a_java_wrapper_and_the_jvm_it_runs_at_once` failed in its cleanup:
  `_running(pid)` -> `/proc/<pid>/stat`.read_text() -> ProcessLookupError [Errno 3]. The helper: os.kill(pid, 0) ok ->
  is_file() True -> the process reaped -> the read raises ESRCH. CONV did not touch the helper (diff read).
- MECHANISM REPRODUCED (python -I): a stat file opened on a live `sleep`, the child reaped, read() -> "ProcessLookupError
  [Errno 3] No such process". FIX: the read caught (FileNotFoundError, ProcessLookupError) -> not running. RED/GREEN by a probe
  forcing the race (read_text patched to raise for /proc/*/stat): before RAISED ProcessLookupError, after `_running -> False`.
  No assert changed; the bridge file 263 passed. Carried with the JOIN fix in one push.

## R-151 (21:54Z) — JOIN-FIX's STOP (one source impossible in app.css alone): RULED candidate A
- JOIN-FIX measured red on T (Chromium 158): the deck file 24 failed / 39 passed, all at :580 (CI on CfT 160: 32). Candidate A in a
  copy (rule B's ink moved into ONE shared base.css rule `body>.cui-banner,.cui-banner.op-print-mark{color:#000!important;
  background:#fff!important;border:0!important;box-shadow:none!important}`, position etc. left on `body>.cui-banner`): deck 63
  passed, cui_marking 89, print_guard 122. B (a second copy in app.css) = the two-copies class R-149 exists to end.
- RULED A. #738's base.css then differs from main's by one split rule: it reaches main with #738's PR and its ADR (stage F).
  LODESTAR loads neither file: no archive member changes (the fixer's reading; the re-verifier checks the pyz lockstep).
- JOIN-FIX2 (Opus) builds A in T and runs the rest of lanes/JOIN.md (the mutant; every listed file; the screen in four themes;
  the real dialog with Background graphics OFF); then JOIN-RV.

## R-152 (23:45Z) — JOIN DONE: JOIN-FIX2 built A (base.css +5/-1), JOIN-RV PASS; carried into #738 with R-150
- JOIN-RV (Opus): diff only rule B's ink split; m1 (strip selector dropped) -> the same 24 deck tests red BY NAME; m2 (the ink
  rule removed) -> the mInk twin's anchor red (JOIN-FIX2's "load timeout" note was a slip); screen: 0 CSS-caused differences
  (3 pages x 4 themes x 4 states, full computed styles and boxes); the real dialog: 84 of 84 strips black on white over 19 runs
  (4 themes, Background graphics OFF / ON, None / Default / Minimum, A4 / Letter, Scale 75 / 150 %, CUI / Unclassified).
- Carry-in (lead): the patch read whole; applied on 019c7e4; deck 63, precommit 179, state_docs 5, wiring 10, pyz current;
  installers RED (stale wheel: base.css ships in it) -> regenerated from this tree -> 75 passed.
- BACKLOG (pre-existing, also on main): no POSITIVE test reads the bars' print ink as black on white — only the mInk twin's
  anchor holds rule B's ink. Stage E's costed list. NOTE: the bottom strip prints 1 px shorter (the theme's border removed).

## R-153 (02:28Z) — #738 on 72f02dd: EVERY job green (browser, test 3.11 / 3.13, floor, cui-guard, print-marking, lodestar 3.10 x3, installers x2); `check` itself FAILED with no runner
- The job (150454362130): started 02:28:15Z, completed 02:28:18Z, runner_name "", steps [] — it never ran a line; its log blob
  does not exist (404 BlobNotFound). Not this branch's code: GitHub never gave it a runner.
- ONE re-run of that job only (the operator's standing OK for one re-run on a CURRENT head, S16-lead; ADR-0564's "one re-run at
  most"). If it fails again the same way, it is reported, not re-run again.

## R-154 (02:29Z) — `check` failed AGAIN (job 150454574766): GITHUB BILLING, not code — reported to the operator, no further re-run
- GitHub's annotation on the job: "The job was not started because recent account payments have failed or your spending limit
  needs to be increased. Please check the 'Billing & plans' section in your settings". runner "", 0 steps — the same shape as
  R-153's first failure (whose log blob did not exist).
- CONTEXT (measured this session): the repository was PUBLIC at the session's start (list_repos) and is PRIVATE now (repos API,
  ~20:35Z). GitHub Actions on a private repository draws on the account's minutes / spending limit. Every job of 72f02dd had
  already run green; only the last 3-second job was refused. UNVERIFIED: the account's actual billing state (only the operator
  can see it).
- CONSEQUENCE: until billing is fixed (or the repository is public again), NO new CI runs — nothing can be called green, and
  nothing merges. The operator decides.

## R-155 (12:46Z) — THE OPERATOR made the repository PUBLIC again ("i made it public again"); measured public; the failed `check` job re-run once (the cause — billing on a private repo — is gone)

## R-156 (12:48Z) — THE OPERATOR: "Polaris won't open native .mpp files now." RECORDED; likely cause read, UNVERIFIED on their machine
- Their report, verbatim (2026-12-12): "make a note that Polaris won't open native .mpp files now." Which POLARIS (desktop icon =
  1.0.294 from their Documents clone, or the installed AppData copy), since when, and the error shown: NOT YET KNOWN.
- LIKELY CAUSE (read on main ad6bfebe, importers/mpp_mpxj.py's Java lookup): SF_JAVA -> JAVA_HOME -> PATH -> …, and a JAVA_HOME
  that holds a java is RETURNED AT ONCE — its version is never asked (unlike LODESTAR's bridge, which asks each candidate and
  needs >= 17). Their JAVA_HOME is Temurin 11 (R-135 / R-138); the current converter class is Java-17 bytecode (major 61) ->
  Java 11 cannot load it (UnsupportedClassVersionError). The July class in their installed copy may predate that (UNVERIFIED).
- NOT caused by this session's merges (ADR-0568 touched print CSS / JS only; CONV changed LODESTAR's bridge, not POLARIS's
  importer) — by reading; UNVERIFIED by execution on their machine.
- WORKAROUND to offer (reversible): SF_JAVA pointed at their Zulu 22 java.exe (both programs honour SF_JAVA as a pin). FIX belongs
  to the POLARIS item after 2.5.0 (R-142): ask each Java its version, as LODESTAR does. POLARIS stays paused (their words).

## R-157 (12:50Z) — THE OPERATOR: "that fixed Polaris." — SF_JAVA = Zulu 22 makes POLARIS open native .mpp again: R-156's cause CONFIRMED in kind
- The only change was the Java POLARIS runs (Java 11 from JAVA_HOME -> Zulu 22 by the SF_JAVA pin): the failure was the Java
  version, as R-156 read. (The exact error text was never seen.) The POLARIS item's fix stands: ask each Java its version.
- CONSEQUENCE FOR THE TEST BUILD: SF_JAVA is a pin in LODESTAR too (mpp_bridge _JAVA_PINS), so their LODESTAR run will now take
  Zulu 22 BY THE PIN — R-138's install-root scan (skip Java 11, find Zulu) will NOT be exercised on their machine. R-138 stays
  UNVERIFIED on Windows; the card / console naming and the converter pin are what their run tests.

## R-158 (13:14Z) — THE OPERATOR RAN THE SECOND TEST BUILD on Windows (2026-12-12): the converter is NAMED, the run works
- THEIR CONSOLE (pasted): download via Invoke-WebRequest; Get-FileHash 4AB3F8DBA204DED13CBB3486A4197A78E64844C49B71593… (= the zip);
  Expand-Archive; `py -3 LODESTAR.pyz` printed "LODESTAR 2.5.0 TEST 2026-12-11 CONV" and "The .mpp converter is
  C:\Users\…\LODESTAR-TEST-CONV\mpxj (MpxjToMspdi.class sha256 db634566a65ad7e1…), the converter this LODESTAR was built with."
  -> lane CONV's naming CONFIRMED on real Windows (D4 (c)); the pin accepted the hand-over's mpxj/ (case rule, real paths) — the
  Windows UNVERIFIED items of CONV-V1 / V2 on "the folder of the hand-over is judged ours" are SETTLED for their machine.
  Java: SF_JAVA = Zulu 22 (R-157), so R-138's install-root scan was not exercised (stays UNVERIFIED).
  The console also said a Desktop shortcut "LODESTAR" was created (lane S): it now starts THIS TEST build's archive.
- A run on another file of theirs: AT THE OPERATOR'S REQUEST nothing of that file is recorded (2026-12-12). The four-UID
  notice check (6997 / 5541 / 5540 / 5543) and the file card are OWED on the Large Test File, which they will load.

## R-159 (13:20Z) — THE OPERATOR'S TEST ON THE LARGE TEST FILE (their Windows machine, the second TEST build): PASS — R-132's hole is CLOSED where it was found
- Their screenshots: the page (Text4 = swimlane, Flag13 = include; 18 items, 1 swimlane) and the deck in REAL PowerPoint (unlicensed;
  OneDrive "upload failed" banner — their machine). THE FILE CARD: "Read with the .mpp converter at C:\Users\…\LODESTAR-TEST-CONV\mpxj
  (MpxjToMspdi.class sha256 db634566a65ad7e1…), the converter this LODESTAR was built with." (lane CONV D4 (a) on Windows).
- THEIR DECK, read by the lead (python -I): 1 slide; the marking twice; NO converter path / hash / user name in any XML (the scan's
  teeth shown); exactly 4 "Done part" shapes — on 4ivItson…, F9LRoj… (complete), CyWehBz…, iX155TL… — and NONE on UID 6997
  (MBGoTUik…), 5541 (LhqIvy…), 5540 (GKx3Xn…), 5543 (XaHBDo…). The page draws the same. R-131's deck (the July converter) had all
  eight shaded. The notice itself was not in the screenshots (the page was scrolled past it); the bars and the deck show its effect.
- The real-PowerPoint check owed since R-131: DONE (the deck opens and draws in PowerPoint).

## R-160 (13:22Z) — lane RS (R-139 Q6): the restore route — THE OPERATOR said "yes" to doing it now, then a hand-off
- RULED SHAPE: whenever a RESTORED record (any door: the JSON record, the workbook form route scripted and with JavaScript off,
  the PPTX and PDF carriers, Compare's two slots) carries done parts, the PAGE says so — default words, the operator's to change at
  close-out: "The shading on these bars comes from the file you restored, not from reading the schedule: LODESTAR cannot tell
  from a restored file whether work stopped before the Stop date. Load the .mpp to have it checked." PAGE-ONLY (never in an
  export, the record, doc.notes or the page's JSON block — as R-90 (4) / CONV's D4); no change to the record format; a page
  holding the schedule itself (not restored) never shows it. Lane brief: lanes/RS.md. Builder RS-B, verifier RS-V1 (Opus: Fable spent).

## R-161 (14:02Z) — lane RS: RS-B DONE; RS-V1 (Opus) 0 PRODUCT / 0 TEXT; ruled
- HELD (RS-V1, the built archive, python3.10 -I, real HTTP): records from pre-C' (f258dcdc) and the real July class (42d92dc9) with
  real Java: 9 shaded bars; 72 restores (3 records x 2 pages x 3 carriers x 2 routes x scripted / no-script): the sentence once
  on the landed page, never on the other, shading kept; head archive 0 of 72. A reload keeps it; reading the .mpp removes it;
  undo / redo / Swap hold; a release past MAX_HELD never shows it; own leak scan clean (teeth shown); looked at in four views.
- COMPARE (RS-B's reading): RULED — the sentence follows the DRAWN document (Compare draws only CURRENT's done parts, grep): a
  restored PRIOR shows it once Swap makes it the drawn one. Showing it for an undrawn prior would be a FALSE sentence.
- TEETH-1 (V6: the sentence on every page survives — no test reads the page NOT holding the restored doc) and TEETH-2 (V7 / V11:
  hidden after a date window / a typed data date survives): TEST-ONLY fixes (RS-FIX1, Sonnet, anti-weakening), each red BY NAME
  on V6 / V7 / V11 re-created from RS-V1's notes; re-verify RS-RV1 (Opus: these tests guard a LAW 2 disclosure).

## R-162 (14:17Z) — lane RS DONE (RS-RV1 PASS: 26 of 26 mutants red by name) and CARRIED INTO #738
- The lead read the src diff whole (web/lodestar_studio.py +40: RESTORED_SHADING one source; restored_shading = no schedule AND no
  digest AND a done part; _restored_notices on the DRAWN document; page_model only). Applied on 16e742d; LODESTAR.pyz rebuilt
  (1,952,457 bytes, 59 members), wheel + nine installers rebuilt; gate: restored_shading 57, pyz 36, installers 75, state_docs 5,
  precommit 179, stopped_tasks 22, py310 11; ruff / format / mypy (195) / bandit clean.
- BACKLOG (NOTES): RS-RV1 N1 (the settings test's docstring names the scripted-route state; it reads the served page) and N2 (the
  title case has no witness that the title was taken); RS-V1: the notice sits below the first screen at 1440x1100, and stays
  while a date window hides every shaded bar. Stage E.
