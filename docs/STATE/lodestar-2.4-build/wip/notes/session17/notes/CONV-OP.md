# CONV-OP — built-archive probe + TEST bundle (lane CONV carry-in, R-147). Agent: Opus 5.5 (Fable spent). Lead A183.
Started 2026-12-11T20:33:10Z. T = $B/wt/b738 (READ-ONLY; 2df26c0 + CONV staged). Scratch $B/scratch/CONV-OP/.
Read: _COMMON-S17, _COMMON-S16, STAGE-RULES, A181, A182, A183 (whole), lanes/CONV.md (CARRY-IN section).
No predecessor notes existed.

## Progress
- 20:33Z BUILD: `bash scratch/CONV-OP/mk_test_build.sh wt/b738 "2.5.0 TEST 2026-12-11 CONV" scratch/CONV-OP/build` (a scratch copy
  of session15/briefs/mk_test_build.sh.txt): "wrote lodestar/LODESTAR.pyz (1,950,131 bytes, 59 members)"; sha256
  58268c3c7e3a243217b7d4ffef48cc772163a5d6879d784eef3c65056604d89a. Against T's STAGED pyz (d232942e…): 59 = 59 members, ONE
  member differs (web/lodestar_shell.py), ONE line: `VERSION = "2.5.0 TEST 2026-12-11 CONV"` vs `"2.4.0"`. No drift.
- 20:34Z HAND-OVER: folder = LODESTAR.pyz + mpxj/ (from `git archive HEAD tools/mpxj`; tools/mpxj untouched by the staged diff:
  index == worktree == HEAD). mpxj/ holds the 28 tracked files: MpxjToMspdi.java, classes/MpxjToMspdi.class, 24 lib/*.jar,
  setup.ps1, setup.sh (setup.sh 100755). The pin: 25 of 25 byte-identical; files under classes/+lib/ == the pin's 25 keys exactly;
  PIN_DIGEST recomputed 6daad6a1… == the module's. ZIP (flat: LODESTAR.pyz + mpxj/ at the zip root, so Windows "Extract All"
  gives one folder; fixed timestamps 2026-12-11 00:00, sorted -> reproducible): scratch/CONV-OP/LODESTAR-2.5.0-TEST-CONV.zip,
  16,408,537 bytes, sha256 4ab3f8dba204ded13cbb3486a4197a78e64844c49b71593ddb07cb1e09d4e248 (scratch/CONV-OP/SHA256.txt).
## THE OPERATOR RUN (20:35-20:39Z). Driver: scratch/CONV-OP/drive_op.py (my own; the REAL page in Chromium via
  tests/web/browser_chrome.chrome_kwargs(), loaded by path; no product test helper). Each run: `python3.10 -I LODESTAR.pyz`, NO
  flags, cwd = the unzipped folder, env -i HOME=<scratch home> PATH=<java logging shim>:/usr/bin:/bin LANG=C.UTF-8 (no
  xdg-open here -> "No browser was opened", the page driven at /launch then /onepager). Fresh unzip of the ZIP into op/unzipped.
  "Installed POLARIS": op/home/.local/share/ScheduleForensics/tools/mpxj = the JULY class fetched by gh at 42d92dc9 (sha256
  1a2c05dc0d4e038a…, = R-135; its .java has no TimephasedData call) + lib (the lib tree at 42d92dc9 == T's: 24 blob shas equal).
  Twin 00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp chosen through #lsFile; fields chosen in the card's selects (Text29 / Flag18,
  CONV-V2's mapping); the first-run tour closed by its own "End the tour" button (it intercepted the export click on try 1).
- A (mpxj/ beside): start line "The .mpp converter is <unzipped>/mpxj (MpxjToMspdi.class sha256 db634566a65ad7e1…), the
  converter this LODESTAR was built with." Upload 5.1 s. Card: "Read with the .mpp converter at <unzipped>/mpxj (… db634566a65ad7e1…),
  the converter this LODESTAR was built with." Notice: "4 bars are drawn without shading: …" listing Unique ID 6997, 5541, 5540, 5543
  (exactly). Headline "16 items · 1 swimlane · 0 milestones · 16 activities". LOOKED (runs/A/04-mapped.png, 05-notice.png,
  06-card.png): the four bars flat, 5542 / 6530 / 6531 shaded, the notice panel, the card naming the folder. DECK exported by the
  page's own link (deck.pptx, 14,101 bytes, 1 slide): Done part shapes = 5 (4ivIts…=5542, F9LRoj…=6530, iX155…=6531, SlBO0Q…,
  kRsO3P…), Done marks 3; the four stopped names carry ONLY Activity / Label / Start date / Finish date shapes, no Done part / mark.
  Deck carries none of: the folder path, "/home/", "MpxjToMspdi", db634566, 1a2c05dc, "ScheduleForensics". JVM: 2 starts
  (-version; one conversion -cp <unzipped>/mpxj/classes:<unzipped>/mpxj/lib/*). Console converter lines name no file. (= CONV-V2 S1.)
- B (mpxj/ DELETED, same machine): start line = the refusal "The .mpp converter was not used: … Passed over: <home>/.local/share/
  ScheduleForensics/tools/mpxj (its MpxjToMspdi.class sha256 1a2c05dc0d4e038a…). Keep the mpxj folder that came with LODESTAR beside
  LODESTAR.pyz."; upload -> the same refusal BY NAME on the page (toast, LOOKED runs/B/03-after-upload.png), nothing drawn;
  JVM starts: 0 (not even -version).
- C CONTROL (teeth of my set-up): the session-16 TEST archive the operator ran (committed, sha256 64c53c6b… = its SHA256.txt), alone
  in a folder, same July root: no converter line; the JVM ran -cp <home>/.local/share/ScheduleForensics/tools/mpxj (JULY); NO
  notice; Done parts 9 incl. all four stopped names, marks 7. THE HOLE reproduced through the real page; A/B close it.
## NOTES (no PRODUCT finding)
- N1 (UI, cosmetic): the card's converter path has no break point and overflows the right panel — in 06-card.png the line
  ".../build/scratch/CONV-" is clipped at the viewport edge (the "ONV-" is unseen). The operator's Windows path
  (…\Downloads\LODESTAR-2.5.0-TEST-CONV\mpxj) will likely clip the same way. Measured by screenshot only (no scrollWidth read).
- N2 (pre-existing words, not CONV's): the refusal ends "Or … File > Save As > XML Format and load that .xml file" (mpp_bridge
  :398, also at HEAD :292). Whether an MS-Project-saved XML carries work blocks is P10 / R-84 (4) (open); with none C' draws as
  today (R-83 L3). For the lead's README words, not a change here.
## UNVERIFIED: Windows itself (the install root is the Linux one, ~/.local/share; LOCALAPPDATA not exercised in this probe);
  real PowerPoint (the deck read as XML only); Edge/Chrome headed (headless shell 158); the operator's own file (not in this container).
