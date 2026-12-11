# CONV-V2 — lane CONV SECOND VERIFIER (LOOP 1 section, R-143). Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z). Edits nothing.
Started 2026-12-11T18:41:18Z. T = /tmp/claude-0/s/802787920585/scratchpad/build/wt/CONV (read-only). Scratch: /tmp/claude-0/s/802787920585/scratchpad/build/scratch/CONV-V2/ (gone with the container: numbers live HERE).
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, RULINGS A181, A182, A183 (R-137..R-143), lanes/CONV.md, CONV-DESIGN-v2, CONV-B, CONV-V1, CONV-FIX1, CONV-RV1 (+RETURNs).
Precondition: CONV-RV1 verdict PASS -> run.
Lens (lanes/CONV.md): (i) the release-built archive from a hand-over layout under 3.10 (with mpxj/ beside; without it + an old POLARIS
install root) — start line, upload, card, notice, exports, restore, Compare; (ii) every converter source vs the pin, hunting a silent
route; (iii) README / docstring sentences vs behaviour; (iv) my own mutants of the pin's identity code.
## Progress
- IMPORT note: I drive the BUILT archive as a subprocess (python3.10 -I LODESTAR.pyz), so PYTHONPATH plays no part; T's src is in
  the archive (build_lodestar.build() from T into scratch: sha256 9ee0cddbb6f9faaa… == RV1's; base from wt/b738: 31b29c4d… ==
  the committed pyz, so the build is deterministic). July class fetched by gh at 42d92dc9: sha256 1a2c05dc0d4e038a… (= R-135);
  July lib tree at 42d92dc9 == T's lib (24 blob shas equal).
## (i) THE USER PATH, the release-built archive, Python 3.10.20 -I, a clean env (env -i: HOME, PATH=<java logger>:/usr/bin:/bin,
  LOCALAPPDATA), driven over HTTP only by MY driver scratch/CONV-V2/drive.py (no test helper imported). The "java" on PATH is a
  logging shim that execs /usr/bin/java (Java 21): it records every JVM start. July installs: $HOME/.local/share/ScheduleForensics
  /tools/mpxj AND $LOCALAPPDATA/ScheduleForensics/tools/mpxj (the Windows root, simulated on POSIX — _install_roots reads it).
  Twin = 00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp, mapped Text29/Flag18. 18:45-18:47Z.
  * RED (driver's teeth) — base archive daee665, no mpxj beside, July roots: the JVM ran the JULY class from the LOCALAPPDATA root
    (logged -cp …/appJ/ScheduleForensics/tools/mpxj/classes:…), no notice, pptx "Done part"/"Done mark" shapes (9, 7), restored
    deck (9, 7); console: no converter line. THE HOLE, through the real archive on 3.10.
  * S1 — T archive + mpxj/ beside (the right hand-over), same July roots: start line "The .mpp converter is <hand>/mpxj
    (MpxjToMspdi.class sha256 db634566a65ad7e1…), the converter this LODESTAR was built with."; upload 303; card names <hand>/mpxj
    db634566…; notice "4 bars are drawn without shading…" listing exactly 6997, 5541, 5540, 5543; pptx (5, 3) = 9-4 Done parts;
    pptx/pdf/xlsx (members, PDF streams inflated) carry no scratch path, "/home/", "MpxjToMspdi", our or July's sha (each grep sees
    the export's words); page JSON blocks: none; restore of the pptx: card names NO converter, done parts (5, 3) kept; Compare
    (PRIOR .xml, CURRENT .mpp): CURRENT slot line names <hand>/mpxj, PRIOR none; compare pptx/pdf/xlsx + JSON blocks no leak;
    console: exactly 2 "Read with…" lines for 2 conversions, no file name; JVM runs: 2, both -cp <hand>/mpxj. HELD.
  * S2 — T archive, NO mpxj beside, July roots (the operator's case): start line = the refusal naming BOTH July folders
    "(its MpxjToMspdi.class sha256 1a2c05dc0d4e038a…)" + the one fix, no pin invitation; upload refused by name on the page; exports
    422; Compare CURRENT refused by name (PRIOR .xml loads); JVM starts: 0 (not even -version); console converter lines 0. HELD.
## (ii) EVERY PLACE A CONVERTER CAN COME FROM (18:47-18:48Z), same driver, T archive, 3.10 -I (S = scratch/CONV-V2):
  P1 nothing beside, OURS in ~/.local/share root -> used + named there (start, card, Compare slot, 2 console lines), 4 notice UIDs.
  P2 JULY beside (mpxj/), OURS in the LOCALAPPDATA root, July in ~/.local/share -> July beside passed over, OURS (LOCALAPPDATA) used
     + named; JVM -cp = that root only. P3 LODESTAR_MPXJ=July with OURS beside -> refused by name ("which LODESTAR_MPXJ points to, is
     not the converter this LODESTAR was built with (classes/MpxjToMspdi.class differs) … Correct or remove that setting."); upload
     refused; JVM 0. P4 SF_MPXJ_HOME=July -> the same, named SF_MPXJ_HOME. P5 LODESTAR_MPXJ=ours (nothing beside, July root) -> ours.
  P6 LODESTAR_MPXJ=July + SF_MPXJ_HOME=ours -> refused on LODESTAR_MPXJ (the first set pin is the answer). P7 checkout layout
     (<repo>/lodestar/LODESTAR.pyz + tools/lodestar/build_lodestar.py + tools/mpxj=July) -> passed over, named. P8 macOS root
     (~/Library/Application Support/ScheduleForensics/tools/mpxj = July) -> passed over, named. P9 tools/mpxj beside = July, ours in
     ~/.local/share -> July passed over, ours used + named. P10 RELATIVE pin ../conv/july (cwd = the hand folder) -> refused by name.
  P11 LODESTAR_MPXJ="" -> not a pin; the search runs (ours in root used). NO SILENT ROUTE among the places: in every run the JVM
  started (logged by the PATH shim) only with -cp of a folder byte-identical to the pin, and that folder is the one named.
  Java facts re-measured (JDK 21, scratch/CONV-V2/jx): `-cp lib/*` LOADS a hidden lib/.h.jar ("HIDDEN JAR LOADED"); does NOT load
  lib2/h.Jar on Linux (ClassNotFoundException) — the _loaded_from docstring's claims hold. The 24 pinned jars: NO manifest Class-Path
  (python zipfile scan) — the docstring's "(the vendored jars carry none)" holds.
## (iii) SENTENCES vs BEHAVIOUR (18:50-18:55Z)
- gh commit history of tools/mpxj/classes/MpxjToMspdi.class (main): 52d84aee (05-25), 50b1d528 (07-07), cef1c000 (07-14),
  42d92dc9 (07-16), 163d1942 (09-15) — five classes; the docstring's "the July 2026 converters (… of 42d92dc9 and older)" and
  _PIN's "163d1942 (2026-09-15, the first that writes TimephasedData)" hold; tools/mpxj/lib: ONE commit, 52d84aee — "unchanged
  since 52d84aee" holds. Manifest Class-Path: none in the 24 jars (holds). lib/* hidden jar loaded / .Jar not on Linux (holds).
- converter_at_start "no Java asked": the PATH java shim logged 0 `-version` at start in S2, P5, P7, P11 (holds).
- The page's help sentence (lodestar_studio ~:207) "A .mpp needs Java 17 or later and LODESTAR's converter folder (mpxj)": true.
- lodestar/README.md has NO converter / .mpp sentence today (grep: none) — §6's sentences are the lead's at close-out; nothing
  false there now. Root README.md :486 tells POLARIS users "point SF_MPXJ_HOME at a tools/mpxj copy" — SF_MPXJ_HOME is ALSO a
  LODESTAR pin: one set to an installed POLARIS's July folder now makes LODESTAR refuse every .mpp, LOUDLY and by name (P4) — NOTE.
