# CONV-A — lane CONV ATTACKER (session 17, lead A183). Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
Started 2026-12-11T16:11Z. T = $B/wt/b738 (READ-ONLY, daee665). Scratch: $B/scratch/CONV-A/ (gone with the container: numbers live HERE).
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, RULINGS A181, A182, A183, lanes/CONV.md, CONV-D.md, CONV-D-RETURN.md, CONV-DESIGN.md.
Note: the lane brief names `notes/CONV-ATTACK.md`; the launch message names `notes/CONV-A.md` -> THIS file is the attack notes
(CONV-ATTACK.md is a pointer to it).
Designer scratch $B/scratch/CONV-D/ SURVIVES in this container (same session) — I use its fetched INPUT blobs only after
re-hashing them myself; every census below is MY OWN code.

## Progress
- (by 16:20Z) A1 CENSUS OF THE CLASS (my own gh API calls, blobs fetched + hashed here into scratch/CONV-A/hist):
  commits?path=tools/mpxj/classes/MpxjToMspdi.class -> 5 commits; my sha256 / size / major / `setWriteTimephasedData(true)` in
  .java / the name in the class constant pool:
  163d1942 db634566a65ad7e1 9742 61 1 1 | 42d92dc9 1a2c05dc0d4e038a 9683 61 0 0 | cef1c000 830b17ab0d7af4dd 3096 61 0 0 |
  50b1d528 3c845c6927c02d9c 1362 61 0 0 | 52d84aee 5354d85e414c1a57 1362 65 0 0   == M2 exactly. SURVIVED.
  WIDER than M2 (main's history only): the class at the head of ALL 23 remote branches -> only 3 blobs, each one of the five
  (624f4c06 = 163d1942 x10, 05fb6972 = 42d92dc9 x8, 632b2e5a = 52d84aee x5). No unknown committed class anywhere on the remote.
- (by 16:20Z) installer manifest (installer/install-tier1.ps1 $MpxjManifest, MpxjRef 163d1942) == sha256 of T's tools/mpxj, 28 of 28
  files (CRLF stripped) -> a FRESH download install is byte-identical to the pin's 25. `git ls-files --eol tools/mpxj`: class + 24
  jars `i/-text w/-text attr/text=auto` (binary by detection: a Windows autocrlf checkout does not touch them). Installers never
  run javac/setup (grep template.*: none); workflows: no javac / setup.sh (grep). 
- (by 16:20Z) DEV REBUILD (P7): javac 21 of T's MpxjToMspdi.java against T's lib: WITHOUT --release (what setup.sh/setup.ps1 do) ->
  sha 9e959d86… (major 65: a Java-21-only class) -> refused under the pin, as the design says; WITH `--release 17` ->
  db634566… BYTE-IDENTICAL to the vendored class. So the pin is reproducible from source, and only setup.sh's own rebuild is
  refused (it would also not run on Java 17-20 — a defect of setup.sh, NOTE).
- (by 16:20Z) converting all 29 tracked .mpp with BOTH converters (my own script scratch/CONV-A/convert_all.sh: java -cp like the bridge;
  old = T's lib + 42d92dc9's class; new = a copy of T's tools/mpxj) -> conv/{old,new}/NN.xml. Census script scratch/CONV-A/
  scripts/census.py (own ElementTree counts + T's reader and `_shading`/`unshaded_why`), xmldiff.py (own bytes check).
- (by 16:20Z) OWN CONVERSION + CENSUS DONE (58 conversions rc=0; JDK 21; census on T's tracked archive 31b29c4d… via zipimport,
  Python 3.10.20 -I -B; ElementTree counts are mine). PRINTED:
    old 29 files; TPD>0 in 0 ; TPD==0 & progress 26 ; progress 5518 ; shaded 5510 stopped 0 withheld 0 TPD 0
    new 29 files; TPD>0 in 29 ; TPD==0 & progress 0 ; progress 5518 ; shaded 5340 stopped 166 withheld 4 TPD 46512
    min new TPD (3, 'Jacked up Schedule 2.mpp'); per file: old shaded - new shaded == new stopped + withheld on 29/29.
    xmldiff (own bytes check: new minus every "\n<indent><TimephasedData>…</TimephasedData>", <CurrentDate> ignored):
    "old==new-minus-TPD: 29 same, 0 differ"  (designer checked the twin only; now all 29).
    Twin (16.xml) by the reader + C': old [(6997,0.736842,'',0 segs),(5541,0.767857),(5540,0.767857),(5543,0.892857)] all
    SHADED, unshaded_why '' ; new: all four done_part None, "its recorded work stops…", 2/3/3/2 segments.  == M1's verdict at
    the library level (the page / server route NOT RE-RUN: M1 + R-132 OPFILE2 are its testimony).
  FORMATS: every one of the 29 committed .mpp is CompObj "MSProject.MPP14" (intake.file_format) — the population says NOTHING
  about MPP8/9/12 files the intake also sends to the converter.
- (by 16:20Z) OWN PIN PROTOTYPE (scripts/pin.py; identity = files under classes/** + lib/*.jar any case, folder-jars walked; relpath +
  sha256 exact), pin from T's tools/mpxj, Python 3.10 -I:
    pin: 25 files, class db634566a65ad7e1
    MATCH vend | MATCH linked (symlinked folder) | MATCH ro (chmod -R a-w; NB run as root, so read-only is not truly tested) |
    MATCH readme (lib/README.txt + notes.txt: not loaded) | REFUSE july differ classes/MpxjToMspdi.class |
    REFUSE jarswap differ lib/jsoup-1.22.1.jar | REFUSE upper missing jsoup….jar extra jsoup….JAR | REFUSE jardir extra
    lib/evil.jar/org/E.class | REFUSE extracls extra classes/MpxjToMspdi$1.class | REFUSE hidden extra lib/.old.jar
  git archive of tools/mpxj (plain, -c core.autocrlf=true tar, and zip extracted): MATCH x3.
  TIME (17,546,688 B, 25 files): warm 17.0 / 15.6 ms; "cold" after posix_fadvise DONTNEED 37.3 / 34.8 / 29.6 ms (the host
  cache may still serve; Windows + an on-access scanner UNVERIFIED).
  hashlib.file_digest on 3.10: False (a 3.11 API: the builder must loop read(), as my prototype does).
  Vendored jars with a manifest Class-Path: 0 of 24 (zipfile, own check).
- (by 16:20Z) JVM LOADING (P3), the pinned folder on -cp exactly as _run_converter builds it, Project5.mpp, TPD counted:
    baseline rc=0 TPD=320 | CLASSPATH=<old classes> rc=0 TPD=320 | JDK_JAVA_OPTIONS=--class-path <old> rc=0 TPD=320 |
    JAVA_TOOL_OPTIONS / _JAVA_OPTIONS / JDK_JAVA_OPTIONS = -Xbootclasspath/a:<old classes> -> rc=1 (NoClassDefFoundError);
    with the jars too -> rc=1 (ExceptionInInitializerError, JAXB: "classLoader is null").
    -verbose:class: with -Xbootclasspath/a the JVM loads "MpxjToMspdi source: …/old_mpxj/classes" (the OLD class), without it
    "file:…/vend/classes/". => P3 FALLS AS WORDED (the env the bridge passes through can make the JVM load a class the pin never
    hashed) but every such run I could make FAILED LOUDLY (rc 1 -> the bridge refuses by name); no SILENT route found. It is the
    bridge's existing named limit (JAVA_TOOL_OPTIONS etc., docstring "Stated limitations"); the README/ADR sentence "checks all 25
    files … byte for byte" must not claim more than that.
- (by 16:20Z) T's REAL search (_find_mpxj from T's archive, HOME in scratch, no pins), layouts:
    L1 pyz alone + install root July -> T PICKS install July 1a2c05dc (the operator's hole)
    L2 pyz + app/tools/mpxj July + install vendored -> T PICKS app/tools/mpxj July (the hole WITHOUT any POLARIS install)
    L3 app/mpxj vendored + install July -> vendored | L4 app/mpxj symlink -> vendored copy -> vendored
    L5 app/mpxj OLD class + no lib, install vendored -> None "…is incomplete: its lib folder holds no .jar file."
    L6 app/mpxj July g+w (root's group), install vendored -> app/mpxj July (group allowed as owner's own)
  => under D2 ("only an IDENTITY mismatch is passed over"): L1 refused, L2 -> install vendored, L5 STILL refused although a
  matching converter exists later (loud over-refusal, by the kept ORDER; NOTE for the fold).
- READ, not runnable here: template.ps1 :241-242 keeps an installed converter ("existing copy kept"); no installer persists
  SF_MPXJ_HOME / LODESTAR_MPXJ (grep setx / SetEnvironmentVariable / export: 0); the file card is built from OnePagerDoc
  (`_card_said(doc)` -> `card_line(doc)`), the per-slot carrier that also feeds the record -> D4(a) has no page-only seam today.
- NOISE: during my census the proxy refused 4 connections to www.google.com:443; my processes were python file reads and java
  (no network code) — the precedent (R-98 N6) is a full Chromium of another chain (HOT-CLOSE). NOT traced (no strace run).
  (times: `date -u` read 16:19:53Z after these steps; no earlier stamp was taken.)

## VERDICTS per premise of CONV-DESIGN §4 (each by an executed probe above unless marked)
| P | verdict | the printed line |
| P1 converter decides TPD; vendored writes it on every committed .mpp | SURVIVED for the 29 (all MPP14); LIMIT: MPP8/9/12 untested | "new 29 files; TPD>0 in 29" / "old … TPD>0 in 0" / "old==new-minus-TPD: 29 same" / formats Counter({MPP14: 29}) |
| P2 every historic converter differs from the pin | SURVIVED (wider: 23 branch heads too) | 5 class sha256 distinct; branch heads only blobs 624f4c06/05fb6972/632b2e5a |
| P3 what the JVM loads == _loaded_from's set | FELL AS WORDED (env -Xbootclasspath/a loads the OLD class); no SILENT route found (all rc=1) | "MpxjToMspdi source: …/old_mpxj/classes"; "JAVA_TOOL_OPTIONS_bootcp rc=1" |
| P4 only this user can change files between hash and load | SURVIVED on POSIX by the existing ownership rule (read; not raced); UNVERIFIED Windows (no owner/ACL check there at all) | — |
| P5 no committed file reads differently | SURVIVED (reader untouched; census == M3 NEW) | "shaded 5340 stopped 166 withheld 4" |
| P6 no file newly refused/withheld | SURVIVED (the pin reads no file; 0/29 TPD-less with the vendored converter) | "TPD==0 & progress 0" |
| P7 checkout == pin; dev rebuild refused | SURVIVED + refined: setup.sh's javac (no --release) -> 9e959d86 (major 65) refused; `javac --release 17` -> db634566 identical | sha lines above |
| P8 Windows names / release zip / install copy | zip + git archive (autocrlf) MATCH; installer manifest == T 28/28; Windows itself UNVERIFIED | "MATCH mpxj" x3 |
| P9 naming carries no content, reaches no export | NOT TESTABLE (nothing built); RISK: the file card reads OnePagerDoc, no page-only per-slot seam exists | read |
| P10 passing over cannot change an output | SURVIVED for identity; NOTE L5: a refused-but-earlier candidate still blocks a later matching one (loud) | L5 line |
| P11 no operator relies on a non-matching pin | SURVIVED (R-135; no installer persists a pin: grep 0) | read |
| P12 hashing negligible | SURVIVED: 16-17 ms warm, 30-37 ms after fadvise eviction; Windows AV UNVERIFIED | times above |
| P13 hand-over folder byte-identical | PROCESS premise; the TEST build of 2026-12-11 was handed with NO folder (R-135) — the pin makes a missing folder LOUD | — |
| P14 std-lib, 3.10 | SURVIVED with a trap: hashlib.file_digest absent on 3.10 | "file_digest on 3.10: False" |
M4 (restore) NOT RE-RUN (R-131/R-80 (iii): no export carries a build identity — testimony). M5 (POLARIS importer) NOT RE-RUN.
