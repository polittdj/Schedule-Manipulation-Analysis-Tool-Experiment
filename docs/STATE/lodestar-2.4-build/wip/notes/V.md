# Stage V — the attack (notes, kept current as I go)

Agent started 01:57:08Z 2026-12-02 (resumed-run brief). The only 'V attack' transcript is my own:
the stage HAD NOT STARTED before me (no V.md, no V/ folder existed at 01:57Z). Everything below is mine.
I edit NO repository file. Scratch: build/V/.

Tree at start: HEAD 1ef0ce91, working tree = A3's four modified files (LODESTAR.pyz, test_txlog_law1.py,
test_lodestar_pyz.py, build_lodestar.py). Nothing else.

## Status board (update after every step)
- [x] 1 PARITY DONE 02:27Z (V/parity.py): 24 files (15 tracked fixtures all targets; Large_Test_File, Leveled and SRA_Large2 at 150 targets each; 3 FRESH conversions through the bridge + Hard_File + Project3/4 all targets): 1,590 targets, 60,252 slack values, 0 trace/minute/day mismatches, 0 refusals; reader fields equal except Schedule.calendars (F-CALS).
- [x] 2 HAND ARITHMETIC DONE 02:26Z: three triples derived from raw XML (V/hand_find.py prints the facts; arithmetic in the Log) - all three agree with the module.
- [x] 3 TEETH DONE 02:21Z: 110 mutants (V/mutants.py, results V/mut/results.tsv). Slack module: 34/34 real mutants killed by name + my equivalent control S31 survived as designed. Reader/display/select: 75 mutants, 69 killed; SURVIVED: R05d, R05g (elapsed lag formats other than 8/20 can be counted as working time), D07 (_trim tie rounding), D14 (cost tie rounding), D15 (estimated elapsed duration formats shown as working days), D16 (equivalent: no Work key is ever in duration_formats).
- [x] 4 REFUSALS / HONESTY DONE 02:26Z - V/cases.py (50 hand-built documents x every task + a missing UID): EQUAL 135, BOTH-REFUSE 72, ENGINE-ONLY 36 (the replica refuses where the engine answers: percent / elapsed / unknown-format lag, undated on the path, 'unsolved'), DIFF 0, REPLICA-ONLY 0, CRASH 0. V/display_probe.py: a bare task shows '' under all 21 keys; 9,908 shown Duration / Start / Finish / % values on 6 files equal the product's arithmetic and reports.onepager.mdy.
- [x] 5 XML + size hardening DONE 02:05Z - V/xml_attack.py: 139 inputs (112 = 7 DTD/entity kinds x 16 encodings/placements), BAD 0; every refusal < 1 ms, no canary in any message; cap exact = read (0.29 s), cap+1 = refused before parse. V/scale.py: read time is NOT bounded by the cap (see finding F-SCALE).
- [x] 6 BRIDGE DONE 02:10Z (V/bridge_attack.py, V/bridge_attack2.py, V/pyz_probe.py, V/real_refuse.py). Not done: line-by-line table against importers/mpp_mpxj.py beyond discovery/argv/tmpdir (read, not tabulated).
- [x] 7 PYTHON 3.10 DONE 02:22Z: V/dump310.py under /root/.local/bin/python3.10 -I -S vs 3.13 on 5 files: 301,996 lines identical (sha256 091ed859...06ccd): 294,880 value/display pairs, 424 slack tables, 34 select() calls; no third-party module; AST scan of the three modules for 3.11+ names: none.
- [x] 8 INTEGRATION DONE 02:23Z (V/integration.py): census green as registered, RED naming lodestar/mpp_bridge.py when unregistered; member oracle 57=57, RED without the bridge / with an extra; import scan RED on pydantic (top-level and lazy), a non-member product module, the engine. BLIND spots (pre-existing): see F-CENSUS.

STAGE COMPLETE 02:28Z - all eight attacks run; return made. (attack 3: V/mutate.py (resumable: results appended to V/mut/results.tsv, one line per mutant; re-running skips ids already there). Scratch tree V/mut/src = copy of src/schedule_forensics; pytest run from the repo root with PYTHONPATH=V/mut/src.
NEXT STEPS in order: 5 XML hardening; 6 bridge (read + execute); 3 teeth (mutants vs builders' tests, pytest -x); 7 py3.10; 8 integration pins; 2 hand arithmetic; rest of 1 (Hard_File, Project3/4, SRA, fresh conversion); display() honesty.

## Findings (severity / claim refuted / reproducer / expected vs observed)

## Findings so far (details in Log)
- F-KILL (should-fix): SIGTERM or SIGKILL of LODESTAR mid-conversion leaves lodestar-mpp-*/ {input.mpp, MPXJ working copy, converted.xml} in the temp folder, the converter keeps running as an orphan and finishes writing into it; nothing sweeps it later. Refutes 'removed on every path' (G6/D7). Reproducer V/bridge_attack2.py section 6i. SIGINT IS clean.
- F-CLASS (should-fix/note): _failure() quotes any INDENTED dotted token of stderr as 'the class' (regex _THROWN third alternative `[ \t]+`): stderr line '   acme.secret.ZQXCANARY7781' -> message '(exit 1, acme.secret.ZQXCANARY7781)'. Refutes A2 D-2 'no stderr text is ever quoted'. Reproducer V/bridge_attack.py section 6e.
- F-SCALE (note): read time is not bounded by the 64 MB cap: 0.1 MB file with 200 task calendars on a 300-year-holiday base = 20 s; 5.7 MB with 32,000 year-long exceptions = 17.5 s. V/scale.py.
- F-CALS (note): Schedule.calendars holds only the calendars a task (or the project) names - 2 of 20 on the Large files - not 'the product Calendar registry field for field'. No slack effect (0 mismatches).
- F-WALK (should-fix) DEMONSTRATED 02:10Z: with no mpxj folder beside the archive, discovery takes 'tools/mpxj' from ANY ancestor folder, and then a 'jre' folder beside THAT converter; with no Java on PATH/JAVA_HOME, capability() alone EXECUTED a planted <ancestor>/tools/jre/bin/java ('planted program ran as root with args: -version'). An archive run from under a world-writable tree (/tmp on POSIX; C:\ on default Windows - UNVERIFIED there) runs another user's program. The product's _mpxj_home walks up the same way (mpp_mpxj.py:156); the jre-beside-the-found-converter step is the bridge's own.

- F-TEETH-LAG (should-fix): mutant R05g - _WORKING_LAG_FORMATS widened by EVERY elapsed code except 8 and 20 (4, 6, 10, 12, 36, 38, 40, 42, 44, 52) - passes all 240 builders' tests. The contract's 'elapsed lag is refused' is pinned for 'elapsed days' (8) and 20 only.
- F-TEETH-TRIM (should-fix): mutant D07 - display's two-decimal rounding half-up -> half-even - passes all tests. Ties are COMMON: 1 h / 5 h on an 8-hour day = 0.125 / 0.625 d ('0.13 d' vs '0.12 d').
- F-TEETH-ED (note): mutant D15 - estimated elapsed DURATION formats (36..44, 52) shown as working days instead of 'ed' - passes all tests. D14 (cost tie rounding) also survives (a tie needs a fractional hundredth; low).

- F-CENSUS (note, PRE-EXISTING test weakness, not this unit's): the Law-1 transport census is a text-token scan: `from subprocess import run`, `os.system(`, `os.popen(`, `os.execv(`, `import urllib.request as u; u.urlopen(` in a new module are NOT seen. The archive import scan passes `import tomllib` (3.11+ std-lib) and dynamic imports: nothing that CI runs proves 3.10 compatibility of a member.

## Held (attacks that failed to refute)

## Log

- 01:58Z `python -u V/parity.py all <7 small fixtures>` -> TOTAL targets=202 values=1727 nonzero=1315 FAULTS=0
- 01:58Z `python -u V/parity.py all Project5 Project2 EVM1 EVM2 jacked_up_1 jacked_up_2 TP4_v1 TP4_v5` -> TOTAL targets=325 values=10149 nonzero=7715 FAULTS=0
- 01:59Z `python -u V/parity.py 150 work/mspdi/Large_Test_File_Leveled.xml Large_Test_File.xml` -> targets=300 values=16406 nonzero=14044; slack FAULTS=0; 2 faults both 'CALENDAR SET product=[20 uids] replica=[3, 68]'
  (parity.py compares: task set, start/finish/summary/active/milestone/calendar_uid/name/duration/percent per task, link multiset (pred,succ,type,lag), project start, status date, project calendar + every calendar field for field, then per target: trace set, minutes, days, of())

- 02:02Z `python -u V/cases.py` (uses V/mk.py builder + V/both.py two-sided runner) -> TALLY {'EQUAL': 135, 'BOTH-REFUSE': 72, 'ENGINE-ONLY': 36} BAD 0. `-v` prints both sides' numbers.
  Hand-checked from my own XML (so not builder-generated): case 10 worked Saturday on the SUCCESSOR's calendar: pred finish Fri 17:00, succ start Mon 13:00 -> Sat 480 + Mon 240 = 720 (replica 720, engine 720; 240 on the project calendar);
  case 10c holiday Thu on successor's calendar: Wed 17:00 -> Mon 13:00 = Fri 480 + Mon 240 = 720 (both 720);
  case 11 24-hour successor calendar (ONE block => no segments => engine's contiguous ruler from the project start's 08:00): Wed 17:00 -> 2*1440+540=3420; Sat 03:30 -> 5*1440+max(210-480,0)=7200; free 3780 (both 3780). TRUE elapsed is 3510: the engine's own quirk, replicated as documented (product observation, not a replica fault).
  case 18: a row with <IsNull>true</IsNull> is NOT a blank row for either side (both test == "1"); it becomes an undated scheduled task, and with one link on the UID-0 summary every target is 'unsolved' (documented over-refusal).

- 02:03Z `python -u V/xml_attack.py` -> TOTAL inputs=139 (DTD/entity x encoding matrix: 112) BAD=0 SLOW=2 (3,000,000 nested elements read in 2.08 s; 400,000 minimal tasks read in 4.98 s - both accepted documents, not refusals)
  DTD kinds: internal entity, 10^10 entity bomb, external SYSTEM entity, parameter entity, empty DOCTYPE, DOCTYPE SYSTEM, DOCTYPE PUBLIC
  encodings: UTF-8 (no decl / decl / BOM), UTF-16 LE/BE with BOM, UTF-16 LE/BE without BOM with and without a declaration, UTF-32 LE BOM, UTF-32 BE, latin-1, cp1252, UTF-7, whitespace variant, after comment+PI
  cosmetic: cap+1 message reads 'The file is 64.0 MB; a schedule of at most 64 MB can be read.'
  a <Project> in a foreign namespace is read (the product strips any namespace too)
- 02:05Z `python -u V/scale.py`:
  100k/200k/400k minimal tasks: 1.15/2.38/4.83 s (linear)
  2,000 / 8,000 / 32,000 year-long holiday exceptions on the project calendar: 1.60 / 6.90 / 17.47 s (0.4 / 1.4 / 5.7 MB)
  50 / 200 task calendars each based on one base with 300 year-long holidays: 5.15 / 19.97 s for a 0.1 MB file (each used calendar re-walks its base chain)
  20k / 80k FS chain: read 1.02 / 4.04 s, driving_slack 0.06 / 0.30 s (linear)

- 02:07Z `python -u V/bridge_attack.py` (fake JVM at V/fake/java, LODESTAR_JAVA pin, PATH emptied, _POSIX_ROOT patched in memory):
  6a version banners: 8 / 9 / 11 / 16 / "0" / none / empty -> refused with 'Java N was found at <path>'; 17, bare "17", 21, 22-ea, CRLF, indented, with two 'Picked up' lines first -> available. HELD.
     (my one 'XXX' row - 'IBM J9 version "8"' then a 17 line -> available - was MY wrong expectation: the regex takes the single-token line; not a finding)
  6c argv: 15 hostile names (-Djava.io.tmpdir=..., --server, '; touch', $(...), backticks, ../../, newline/NUL/ESC, RLO, 500 chars, '', <script>, -cp, @argfile): argv always 7 items ending input.mpp, converted.xml; no marker file created. HELD. (my 'injected' flags on '-Djava.io.tmpdir=' and '-cp' are the bridge's OWN argv items matching my substring check - false positives)
  6d _shown(): control characters never reach a message; '<script>alert(1)</script>.mpp' is shown as 'script>.mpp' (split on '/'); HTML metacharacters are NOT escaped by the bridge (the page must escape) - note for stage C.
  6e stderr: message text, Caused-by text, phrase+trailing content, exit 2 text, 5 MB, undecodable bytes -> never quoted. HELD.  BUT indented dotted token -> quoted (F-CLASS).
  6g non-OLE2 / empty / zip -> refused, no JVM started; _JAVA_OPTIONS with java.io.tmpdir -> refused by name. HELD.
  6h wrong LODESTAR_MPXJ pin -> refused by name; LODESTAR_JAVA naming nothing -> named. HELD.
  INVALID in that run (my fake script lost `sleep`/`ls` when I emptied PATH): 6b and 6f - re-run below.
- 02:09Z `python -u V/bridge_attack2.py`:
  6b hanging `java -version` (timeout patched 20->2): 2.00 s, 'its version could not be read (it did not answer within 2 seconds)'. HELD.
  6c' private dir mode 700, input.mpp 644 inside it, owner the user. HELD.
  6f hanging converter (timeout patched 180->2): 2.01 s, refused by name, directory gone, fake JVM dead. HELD.
  6i SIGINT: clean (dir gone, converter dead). SIGTERM: python exit -15, dir STAYS with converted.xml,input.mpp,mpxj123.dat, converter still running, 6 s later it has written late.txt too. SIGKILL: same. => F-KILL

- 02:09Z `python3.10 -I -S V/pyz_probe.py <archive>` (cwd /):
  1 archive ALONE in an empty folder -> available False, 'there is no mpxj folder beside LODESTAR ...'; no third-party module loaded. HELD.
  2 archive + copied mpxj folder beside it -> available True (java /usr/lib/jvm/java-21-openjdk-amd64/bin/java via JAVA_HOME); REAL conversion of 00_REFERENCE_INTAKE/mpp/Project5.mpp = 845,299 bytes, 145 tasks, 177 links, 1 text field, 0 flag fields; differs from tests/fixtures/golden/project2_5/Project5.mspdi.xml in the <CurrentDate> line only. HELD.
  3 archive at V/pyz/plant/deep/er/, converter at V/pyz/plant/tools/mpxj -> available True, mpxj = the ancestor's. (F-WALK)
  3b + planted V/pyz/plant/tools/jre/bin/java, `env -u JAVA_HOME PATH=/nonexistent-bin` -> capability() ran it (V/pyz/PLANTED-RAN.txt). (F-WALK)
- 02:10Z `python V/real_refuse.py V none|tool|jdk` (REAL JVM, 4 KB of random bytes behind the OLE2 signature): refused 'did not recognise garbage.mpp'; private TMPDIR empty afterwards; a folder named by -Djava.io.tmpdir in JAVA_TOOL_OPTIONS or in JDK_JAVA_OPTIONS stays EMPTY (the command line wins); no mpxj*.dat in /tmp. HELD.

- 02:13-02:15Z `python -u V/mutate.py S01 ... S31` : BASE 240 passed in 31.80s importing from V/mut/src (proof the scratch copy is what the tests import). S01-S30 all killed, each by a HAND-BUILT test in ~1 s (names in V/mut/results.tsv). S31 (my equivalent control: the same rule spelled differently) SURVIVED after 34 s - the driver does report survivors.

- 02:15-02:21Z `python -u V/mutate.py` (rest + second batch). Survivors: R05d 33s, R05g 33s, D07 33s, D14 33s, D15 33s, D16 33s (equivalent), S31 34s (equivalent control). Everything else killed in 1-2 s by a named hand-built test (not by the corpus differential): see V/mut/results.tsv.
  NEXT: 7 py3.10, rest of parity (Hard_File, Project3/4, SRA, two fresh conversions), 8 integration pins, 2 hand arithmetic, display honesty.

- 02:21Z fresh conversions through mpp_bridge.convert (real JVM): '24Hour Calendar.mpp' 1.5 s, 'Hard_File_updated4 24 hour calendar.mpp' 1.9 s, 'Jacked Up Schedule 1.mpp' 1.1 s -> V/fresh/*.xml; no mpxj*.dat in /tmp.
  `python -u V/parity.py all V/fresh/*.xml work/mspdi/Hard_File.xml extra_Project3.xml extra_Project4.xml` -> targets=613 values=23723 nonzero=17236; slack FAULTS 0; 3 x CALENDAR SET (product [1,3,6,8,10,12] vs replica [1,10,12]; [1,16,23,26,36] vs [1,36]).
- 02:22Z py3.10: `cd / && python3.10 -I -S V/dump310.py <repo>/src 150 <5 files>` and `python V/dump310.py ...` -> both 'lines=301996 sha256=091ed859b5b6ada2fac3ab61e4af09923ed3731977e954bbd93da9c866c06ccd', `cmp` identical.
- 02:23Z `python -u V/integration.py V` (results in the status board).
- 02:24-02:26Z HAND ARITHMETIC (raw XML via V/hand_find.py; calendar-day names checked with datetime):
  T1 a LAG - tests/fixtures/test_projects/TP3_Outage_DCMA_Seeded.xml, target 29, task 27. Link 27->29 Type 1 (FS) LinkLag -9600 tenths = -960 min, LagFormat 7. 27 Finish Fri 2026-05-15T17:00; 29 Start Wed 2026-05-27T08:00; calendar 1 Mon-Fri 08-12,13-17, no exceptions; 27 has ONE link out. Working time between: 5/18-5/22 (5 d) + 5/25, 5/26 (2 d) = 7 x 480 = 3360. slack = 3360 - (-960) = 4320 min = 9.00 d. MODULE 4320 / 9.00. AGREE.
  T2 a NON-PROJECT CALENDAR - fresh conversion of 00_REFERENCE_INTAKE/mpp/'Hard_File_updated4 24 hour calendar.mpp', target 94 (CalendarUID 12 'Standard+Sat.': Mon-Sat 07:00-12:00, 12:30-19:00, 19:30-23:30 = 300+390+240 = 930 min), task 95 (project calendar). FS, lag 0. 95 Finish Tue 2026-07-28T17:00; 94 Start Wed 2026-08-12T08:00. On calendar 12: rest of 7/28 after 17:00 = 930 - (300 + 270) = 360; whole days 7/29-8/1 (4), 8/3-8/8 (6), 8/10-8/11 (2) = 12 x 930 = 11160; 8/12 07:00-08:00 = 60. Total 11580 min; / 480 (project day) = 24.125 -> 24.13 d. MODULE 11580 / 24.13. AGREE. (On the project calendar it would be 10 x 480 = 4800: the triple discriminates the successor's-calendar rule.)
  T3 A LUNCH BREAK - tests/fixtures/test_projects/TP1_Library_Progressed.xml, target 33, task 22. FS lag 0. 22 Finish Thu 2026-04-02T10:00; 33 Start Thu 2026-05-07T09:00; calendar 1 standard with lunch 12-13. Rest of 4/2: 10-12 (120) + 13-17 (240) = 360 (a contiguous day would say 420); whole days 4/3 (1) + 4/6-4/10, 4/13-4/17, 4/20-4/24, 4/27-5/1 (20) + 5/4-5/6 (3) = 24 x 480 = 11520; 5/7 08-09 = 60. Total 11940 min = 24.875 -> 24.88 d. MODULE 11940 / 24.88. AGREE.
  Also read by hand: jacked_up_schedule_1 target 21 task 19 (pred on the 24-hour calendar, Finish Sat 2026-09-05T17:00; successor on calendar 1 whose exception makes ALL of September 2026 non-working; 21 Start 2026-10-01T08:00): no working minute between them on the successor's calendar -> 0. MODULE 0. AGREE.


- 02:26Z `python -u V/display_probe.py <6 files>`: bare task -> '' for every key (MinutesPerDay 480 and 600); PT12H -> '1.5 d' / '1.2 d'; TotalSlack 48000 -> '10 d' / '8 d'; FreeSlack -24000 -> '-5 d' / '-4 d'; PT1H -> '0.13 d' (a TIE: 0.125) ; PT5H -> '0.63 d' (tie); Work PT20H -> '2.5 d'; Cost 123456 -> '1,234.56'; DurationFormat 8 PT72H -> '3 ed'; a 1984 baseline finish -> ''. fixture differential 9908 shown values, BAD 0.
  NOTE for stage B: SchedTask.percent (the ATTRIBUTE) is 0.0 for a task whose file stores no PercentComplete, while value(task, 'std:% Complete') is ''. Shading from the attribute would draw 0 % for 'the file says nothing'.
  UNVERIFIED: that MS Project itself shows 1 h as '0.13 days' (no MS Project here).
- 02:26Z repo untouched: `diff -rq src/schedule_forensics V/mut/src/schedule_forensics` identical; `git status --short` = A3's four files only.
- 02:26Z `python V/scale_product.py`: 0.07 MB, 40 task calendars on a 300-year-holiday base: replica 4.24 s, PRODUCT importer 4.39 s -> F-SCALE is the product's own cost repeated.
- 02:26Z `python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py -q -p no:cacheprovider` -> 93 passed in 11.17s (run once by me). The two reports test files: 240 passed in 31.80s as the mutation BASE on a byte-identical scratch copy.
- 02:27Z `python -u V/parity.py 150 work/mspdi/extra_SRA_Large_Test_File2.xml` -> targets=150 values=8247, slack FAULTS 0 (CALENDAR SET 21 vs 3).
- 02:27Z mutation tally from V/mut/results.tsv: 110 mutants, 103 killed; survived: S31 (equivalent control), D16 (equivalent), R05d, R05g, D07, D14, D15.
- 02:27Z `V/repro_walk.sh` (self-contained F-WALK reproducer; recreates and removes its own layout) -> 'planted program ran as root with args: -version'.

## What I did NOT do / UNVERIFIED
- A full line-by-line table of mpp_bridge.py against importers/mpp_mpxj.py: the bridge was read in full; the product module only for discovery (_mpxj_home, _find_java, _portable_jre_dir), the argv, text=True and the temp directory.
- No mutants on mpp_bridge.py (the brief's teeth list names the two reports modules); A2's 104-mutant campaign is carried, not re-run.
- A1's 40,000 + 60,000-document fuzz: carried, not re-run. ruff / mypy / bandit: carried from A3, not re-run.
- Windows and macOS: nothing executed. F-WALK's 'C:\ is writable by any signed-in user' and F-KILL's 'closing the console window' are by reasoning.
- F-KILL on the PRODUCT's own path (importers/mpp_mpxj.parse_mpp): not measured.
- Elapsed lag codes one by one: R05g proves the ten codes 4, 6, 10, 12, 36, 38, 40, 42, 44, 52 TOGETHER are unpinned, R05d proves 40 alone; the other nine alone were not run.
- Memory: nothing in this stage came from stored memory; the two indexed notes were not opened.

- 02:28Z `python -u V/xml_attack.py -v` re-read for the matrix alone: 112 of 112 refused, slowest under 1 ms. 91 by the declaration sentence; 21 never parse at all and are refused for that instead: UTF-32 LE with BOM (7, 'not well-formed ... line 1, column 1'), UTF-32 BE (7, 'column 0'), UTF-7 (7, 'declares a text encoding that cannot be read'). None was read, none expanded an entity, none carries the canary.

## RETURN MADE 02:29Z. Finding ids in the return: V-01 F-KILL, V-02 F-WALK, V-03 F-CLASS, V-04 F-TEETH-LAG, V-05 F-TEETH-TRIM, V-06 F-TEETH-ED, V-07 F-SCALE, V-08 F-CALS, V-09 F-CENSUS, V-10 percent attribute, V-11 message / escaping cosmetics.
To re-run one mutant: delete its line from V/mut/results.tsv, then `cd <repo> && python -u V/mutate.py <id>`.
