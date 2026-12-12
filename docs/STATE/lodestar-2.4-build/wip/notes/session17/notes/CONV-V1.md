# CONV-V1 — first verifier, lane CONV build round (R-139). Opus 5.5 (Fable spent until 2026-12-17 05:00Z). Edits nothing.
Started (date -u): see below. T = $B/wt/CONV (read-only). Scratch $B/scratch/CONV-V1/.
## Progress
- read: _COMMON-S17, _COMMON-S16, STAGE-RULES, A181, A182, A183, lanes/CONV.md
Fri Dec 11 16:57:32 UTC 2026
## (iii-a) THE TWIN, by my own probe with the REAL July converter (16:58-17:10Z)
- July class fetched by gh at 42d92dc9: sha256 1a2c05dc0d4e038a… (= R-135); its lib at 42d92dc9 == T's lib (git blob shas, 24/24).
- probe scratch/CONV-V1/probe/twin.py: install root ~/.local/share/ScheduleForensics/tools/mpxj, nothing beside a fake
  LODESTAR.pyz (_HERE patched), REAL java 21, twin Large_Test_File.mpp through the real upload route (schedule_page.Server),
  mapped Text29/Flag18. Output scratch/CONV-V1/probe/twin.out:
  * base(daee665)/july: "DRAWN; done parts: {6997: 0.736842, 5541: 0.767857, 5540: 0.767857, 5543: 0.892857}", notice False,
    no converter named  -> THE HOLE, RED, with the real July class + real Java (not a stripped XML).
  * base/ours: done parts all None, notice True.
  * T/july: capability available=False, "The .mpp converter was not used: … Passed over: …/tools/mpxj (its MpxjToMspdi.class
    sha256 1a2c05dc0d4e038a…). Keep the mpxj folder that came with LODESTAR beside LODESTAR.pyz. …"; REFUSED, nothing drawn.
  * T/ours (same install root, our class): drawn, four None, notice True, card "Read with the .mpp converter at …/tools/mpxj
    (MpxjToMspdi.class sha256 db634566a65ad7e1…), the converter this LODESTAR was built with."; console printed the same line.
## (i) TOCTOU window, measured (17:01Z) — strace -f -tt -e openat,execve, T's module (sys.path insert; NB `python -I` ignores
  PYTHONPATH and imports the MAIN checkout's editable install — my first strace run did that and showed no hashing: discarded),
  LODESTAR_MPXJ=T/tools/mpxj, real java 21, Project5.mpp, 3 runs (scratch/CONV-V1/probe/toctou.{1,2,3}.st):
  python hashes MpxjToMspdi.class at 42.236784 / 45.431390 / 48.412507; `java -version` execve +37/+40/+36 ms; the converter JVM
  opens the class at 42.488037 / 45.720175 / 48.670774 -> WINDOW 251 / 289 / 258 ms (class hash -> class load), warm Linux.
  The jars: last hashed +29 ms after the class; loaded later still. Named limit Q13 (POSIX: only this user can write the folder,
  the ownership rule; Windows: places alone). NOT raced (a swap inside 250 ms by the same user would run another converter
  while the page names ours: the ruled limit, NOTE).
## (ii) LAW 1, by my own probe (17:05-17:12Z): scratch/CONV-V1/probe/law1.py (+ law1.out), real java, ours BESIDE a fake pyz
  under a temp root named "law1-acct-…"; timeline .mpp + Compare (.xml prior, .mpp current), every export of both pages
  (pptx, pdf with streams inflated, xlsx: every member) and the page's <script type=application/json> blocks grepped for the
  folder, the temp root, the class sha (16 hex and full), "MpxjToMspdi", the July sha: leaks=[] on all 8 (the grep SEES words:
  6997 found in each). /api/state (the page's own repaint JSON) DOES carry the folder (it carries the card) — the page, not an
  export: NOTE. Refusal case (ours removed, July in the install root, an .xml loaded first): the banner names the passed-over
  folder; the doc stays plan.xml; pptx/pdf/xlsx after it: leaks=[]. Print CSS: only .ls-print-zone / #lsPrintPages visible —
  the card (.ls-file) does not print. The ONLY route that converts: server._upload_route -> intake.read -> convert_named
  (grep: no other caller of convert / _run_converter; web/app.py's importer is POLARIS, not an archive member).
## (iii-b) CENSUS by my own driver (17:14-17:24Z): scratch/CONV-V1/probe/census.py — every tracked .mpp/.xml(.gz) (75
  candidates; 3 fieldmaps refused by the intake's own sniff/read) through intake.sniff + intake.read = the REAL bridge (a
  fake archive folder with a copy of tools/mpxj beside it, real java 21); per task (uid, _shading, unshaded_why, withheld).
  * T 3.13: "TOTAL (3, 13) {mpp: [5340, 166, 4], xml: [3348, 99, 5]}" -> the 29 .mpp: shaded 5340 stopped 166 withheld 4 ==
    R-139's line; 29/29 converted_by (<root>/app/mpxj, db634566a65ad7e1); 43 MSPDI converted_by None.
  * base daee665 3.13 (same driver, base src): identical totals; per-file per-task rows digest: 0 of 72 differ (GUARD 3).
  * T 3.10.20 -I through an archive built from T into scratch (build_lodestar.build(): sha256 97390239d2ef5fd8 == CONV-B's):
    "TOTAL (3, 10)" identical; 0 of 75 records differ from 3.13.
  * The C' TABLE: test_schedule_splits run below (gate re-run).
## (i-b) Windows case rule SIMULATED — FINDING F1 (scratch/CONV-V1/probe/normcase.py, os.path.normcase=ntpath.normcase):
  our folder + a SECOND jar whose name differs only in case (lib/MPXJ-16.2.0.JAR, other bytes; possible on a case-sensitive
  NTFS folder or share) -> "upper-other -> differences: [] | judged OURS". The two names collapse on ONE normcase key in
  _identity's `found` dict; the later (sorted) entry is hashed, the other is never hashed, yet Java's lib/* would load both.
  Reverse ("lower-other": other bytes under our lower name) -> refused (the hashed one differs). Windows itself UNVERIFIED
  (whether java.exe's wildcard loads both on a case-sensitive folder). Fix shape (not mine): a second name on one key is a
  difference.
## (v) FIXTURE MOVE (read the whole test diff, 17:25Z): the three named pins (Capability +fingerprint; imports +hashlib,+sys;
  the banner console ("","") -> exactly the one converter line) and setup lines only (FAKE_* constants, the machine fixture's
  _PIN, three tests' setattr/setitem). ONE unlisted assert change: the two archive children's report parse — was
  `json.loads(done.stdout)` (stdout must be ONE JSON document), now "*said, report = lines; assert all(line.startswith('Read
  with the .mpp converter at ') for line in said)" — it permits 0..N converter lines before the report (the builder filed it
  under "HARNESS (no assert)"). Needed by D4 (b); not a weakening of what the test is about; the lead reads it: NOTE.
- 17:25Z running my mutants V1a-V8 (scratch/CONV-V1/probe/mut.py; both lane test files run whole per mutant).
## (iv) MUTANTS (17:25-17:55Z)
- MINE (scratch/CONV-V1/probe/mut.py, mut2.out; copy of T/src + tools/mpxj + tools/lodestar; BOTH lane files run WHOLE).
  CONTROL V0 (no change): pin "22 passed"; bridge "2 failed, 261 passed" — test_from_a_source_checkout_the_vendored_converter_
  is_found + test_a_real_mpp_converts_to_the_schedule_the_committed_golden_holds are COPY-ENVIRONMENT reds (green on T: gate).
  V1a a jar dropped from _PIN (jsoup): RED 13 in pin file (…tracked_converter_file_for_file, …pinned…, …passed_over…, T6 …)
        + bridge vendored/signal tests.
  V1b the MPXJ jar NOT HASHED (byte loop skips lib/mpxj-16.2.0.jar): pin "22 passed", bridge = control -> SURVIVES. F2 TEETH.
  V2 normcase dropped: RED test_on_windows_a_jar_is_one_name_in_any_case.
  V3 pinned mismatch -> `continue` (pin passed over, then places): RED 7 (…pinned_converter_that_is_not_ours…, T6 x6).
  V4 lib filter `.jar` lower only: RED T6[.JAR], test_on_windows…, bridge …judged[an upper-case jar]/[a mixed-case jar].
  V5 links under classes not entered: pin 22 passed; bridge RED …judged[a class in a folder a link in classes leads to].
  V6 console line names the file: RED T5 + bridge banner test. V7 start line asks capability(): RED T5-start[ours].
  V8 a folder named as a jar not extra: RED T6[a folder named as a jar].
- THE BUILDER'S M1-M15 RE-RUN by me (its script copied to scratch/CONV-V1/probe/bmut.py, copies under CONV-V1/bmut; bmut.out):
  all 14 RED BY NAME exactly as CONV-B's notes say (M1 T1+T2; M2 T6 swapped; M3 T6 extra jar/class; M4 T6 .JAR; M5 T8; M6 T7;
  M7 T4+T11-compare; M8 T4; M10 T10; M11 T11; M12 windows; M13 T9 on 3.10; M14 T5; M15 T5-start x3). M9 (lockstep) not re-run
  as theirs; V1a shows the lockstep red on a pin that differs from the tracked files.
- Every builder test is red on some mutant EXCEPT T12 (…java_option_that_loads_another_class_fails_loudly…): it passes on base
  too (pins a named limit); no mutant shown red — NOTE.
## symlinks (scratch/CONV-V1/probe/links.py, finder only): beside = link to July -> passed over; link to ours -> used (db634566);
  ours with mpxj jar -> link to other bytes -> passed over; class -> link to July class -> passed over; classes/net -> outside
  folder with a writer class -> passed over; classes/net -> classes (a loop) -> USED (harmless: only MpxjToMspdi.class is there,
  seen again as net.MpxjToMspdi; it cannot shadow an MPXJ class) NOTE.
## GATE RE-RUN on T (one file per run): converter_pin 22 passed | mpp_bridge 263 passed | intake 38 passed |
  reports/test_schedule_splits 243 passed, 0 skipped (the C' TABLE regenerated with Java: DIFFS 0) | server 197 passed.
## FINDINGS
- F1 PRODUCT (SIMULATED, Windows only): two lib entries whose names differ only in case collapse on one normcase key; one is
  never hashed and the folder is judged OURS ("upper-other -> differences: [] | judged OURS"). Reach: a case-sensitive NTFS
  folder (fsutil/WSL) or a case-sensitive share; whether java.exe's lib/* loads both there is UNVERIFIED. Silent run of an
  unhashed jar -> the pin's guarantee does not hold there.
- F2 TEETH: V1b survives every test of both files: the "same bytes" check is pinned for ONE jar (jsoup, T6 / T9) and the class;
  skipping the hash of any other jar — MPXJ's own — goes green. (Kill: swap each of the 25 pinned files in turn.)
- X1 TEXT (minor): the passed-over refusal then appends the old _MPXJ_WAY ("Keep the whole mpxj folder … beside LODESTAR.pyz, or
  set LODESTAR_MPXJ to it") after "Keep the mpxj folder that came with LODESTAR beside LODESTAR.pyz." — two fixes for one case;
  the start line stutters "No .mpp converter will be used: The .mpp converter was not used: …".
- N1 hash->load window 251/289/258 ms (ruled limit Q13). N2 the archive-child parse assert (fixture move) unlisted. N3
  /api/state and the banner carry paths (page only; refusals carried paths before). N4 T12 has no red mutant. N5 the loop link.
## UNVERIFIED: Windows itself (F1, normcase, real paths, scanner timing); a real race inside the window; MPP8/9/12; -javaagent /
  --patch-module; the operator's file; browser test files (deck, frame, page_space, progress, schedule_page browser) not run by me.
Fri Dec 11 17:41:01 UTC 2026
