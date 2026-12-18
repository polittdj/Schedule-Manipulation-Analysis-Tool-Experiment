# CONV-D — lane CONV designer (session 17, lead A183). Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
Started 2026-12-11T15:55:12Z. T = $B/wt/b738 (READ-ONLY). Scratch: $B/scratch/CONV-D/ (gone with the container: numbers live HERE).
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, RULINGS A181, A182, A183, lanes/CONV.md.

## Progress
- 15:55Z start. Python 3.10.20 (uv) -I for every archive run; Java = /usr/bin/java (21; JAVA_TOOL_OPTIONS proxy flags only).

## (b) CENSUS of the converter class (gh API, commits?path=tools/mpxj/classes/MpxjToMspdi.class; blobs + .java at each sha)
| commit | date | class sha256 (16) | bytes | classfile major | .java calls setWriteTimephasedData(true) | class const "setWriteTimephasedData" | views sidecar | --server |
| 163d1942 | 2026-09-15 | db634566a65ad7e1 | 9742 | 61 (J17) | 1 | 1 | yes | yes |  <- CURRENT (= b738's tracked class)
| 42d92dc9 | 2026-07-16 | 1a2c05dc0d4e038a | 9683 | 61 | 0 | 0 | yes | yes |  <- operator's INSTALLED POLARIS (R-135)
| cef1c000 | 2026-07-14 | 830b17ab0d7af4dd | 3096 | 61 | 0 | 0 | no | yes |
| 50b1d528 | 2026-07-07 | 3c845c6927c02d9c | 1362 | 61 | 0 | 0 | no | no |  <- SMAT-SANDBOX (R-135)
| 52d84aee | 2026-05-25 | 5354d85e414c1a57 | 1362 | **65 (J21)** | 0 | 0 | no | no |
- FIVE converters ever committed; ONE writes TimephasedData. lib/: 24 jars, git blob SHAs IDENTICAL at all five commits and at
  daee665 (`contents/tools/mpxj/lib?ref=` sorted name+sha: one digest 81ed5a382b6a for all; tracked index == API). So the
  "old converter" = old CLASS + today's jars; the lib never changed (MPXJ 16.2.0 throughout).
- Installers do NOT embed the converter (ADR-0299): template.ps1 copies a local tools/mpxj if one is found beside it, else
  KEEPS an installed one ("MPXJ converter already installed … existing copy kept"), else downloads the manifest at the
  build's pinned `mpxj_ref`. => an UPGRADED POLARIS keeps its July converter forever (read, template.ps1 §3b).

## (a) THE HOLE, RED on #738's head (archive built into scratch from T by build_lodestar.build(): 1,931,148 B, 59 members,
sha256 31b29c4d…627d == T's tracked lodestar/LODESTAR.pyz). Driver scripts/drive.py: `python3.10 -I LODESTAR.pyz --no-browser
--no-shortcut --port N` with HOME/TMPDIR in scratch; POST /onepager/upload the twin 00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp;
map lane Text29 (ext:188744015) / include Flag18 (ext:188743979) (SPL-V2's mapping); GET /onepager; GET /export/pptx/onepager.
- OLD layout: app/LODESTAR.pyz alone; HOME/.local/share/ScheduleForensics/tools/mpxj = class 42d92dc9 + lib.
  -> notice_items [] ; done_part_shapes 9 (names incl. 6997 MBGoTU…, 5541 LhqI…, 5540 GKx3…, 5543 XaHB…); page says nothing of a
  converter; console: the 4 usual lines only.  == SHADED SILENTLY (the operator's deck, R-132/R-135).
- NEW layout: app/LODESTAR.pyz + app/mpxj (vendored db634566) -> notice "4 bars are drawn without shading …", items Unique ID
  6997, 5541, 5540, 5543; done_part_shapes 5.  Console/page: no converter named in either run.  (run/{old,new}/drive-twin.json)
- (a) repeated under Python 3.13 (-I): identical verdicts; the decks byte-identical 3.10 == 3.13 (cmp) for both layouts.

## (c) what the OLD converter's XML is; the class a reader-side rule would hit (every tracked .mpp converted twice:
scripts/convert_all.sh, 29 files x {old 42d92dc9, new vendored}, all rc=0; own parse scripts/census.py + asgwork.py — ElementTree,
not the reader — and the reader/web helper (`_shading`, `unshaded_why`) from the built archive under 3.10)
- Twin: OLD XML == NEW XML with every <TimephasedData> element removed, byte for byte, except <CurrentDate> (the conversion's
  clock). OLD: 21,446,999 B, TimephasedData 0, Assignments 2,115; NEW: 22,970,660 B, TimephasedData 5,158, Assignments 2,115.
  => THE SIGNAL: the old converter writes NO <TimephasedData> anywhere; everything else identical.
- 29 .mpp, NEW: TimephasedData > 0 in 29/29 (min 3, Jacked up 2); files with TPD == 0 and a task in progress: 0.
  progress tasks (non-summary, non-milestone, % > 0) 5,518: with Type 1/2 blocks 5,441; with bookings but NO block 77 (11 per
  Large-Test-File family file: complete, Type 1 fixed-duration, unassigned booking with no Work — e.g. twin 5676..5689); with no
  booking 0. C': shaded 5,340, unshaded STOPPED 166, WITHHELD 4.
- 29 .mpp, OLD: TPD 0 in 29/29; files with TPD == 0 and progress 26/29 (not: Hard_File, Jacked Up 1, 2 — no progress).
  C': shaded 5,510, unshaded 0. => the hole's reach on the committed population: 170 bar-instances shaded silently.
- Per-ASSIGNMENT signal FELL: even NEW has bookings with Work > 0 and no TimephasedData (twin 266; all 29 files but Hard_File,
  Jacked 1/2 have some) — so "a booking with work but no blocks" is not a converter signal; only the WHOLE-DOCUMENT absence is.
- 42 tracked MSPDI (.xml / .xml.gz): 24 have progress and TPD == 0 (the class (4) protects on the .xml door): the 6
  00_REFERENCE_INTAKE/mpp/*.xml (165 / 16 bookings with work, 0 TPD), EVM1/EVM2, commercial_construction, the TP1-TP5 synthetic
  (NO bookings at all) in two places. Their C' shaded bars today: e.g. TP5 102, Project5_FX0x 29 each. A reader-side
  "no TPD + progress -> withhold" rule on the .xml door would unshade all of them.

## (e) THE RESTORE ROUTE (pre-C' archive = f258dcdc's tracked lodestar/LODESTAR.pyz, 1,860,692 B, sha da5aeb8b…, no unshaded_why)
- pre-C' + vendored converter on the twin: 9 Done parts (the four included), no notice — its deck restored into HEAD's archive:
  9 Done parts, notice [] ; HEAD+July converter's deck restored into HEAD: 9 Done parts, notice [] ; control HEAD+vendored deck
  restored: 5. => a restore carries the done parts as written, from any maker, and says nothing (R-90 (4) is the C' side of it).
- The record (format 4) carries no build identity and no "work records read" flag: a restore CANNOT tell a pre-C' / old-
  converter record from a C' record of an unsplit file. The bridge design does NOT close this route: separate item (below).

## POLARIS — same hole? MEASURED (not fixed): T's own importer `importers.mspdi.parse_mspdi` (3.13, PYTHONPATH=T/src) on the
OLD vs NEW conversion: Hard_File_updated3 bookings 110 — leveling-split pieces 4 -> 0, baseline-cost series 86 -> 0,
performed-work records 99 -> 0; twin bookings 197 — split pieces 8 -> 0, performed-work records 191 -> 0. POLARIS's importer has
no fingerprint (grep sha256/hashlib: none in importers/mpp_mpxj.py) and template.ps1 KEEPS an installed converter on upgrade.
=> POLARIS reads ADR-0491 / 0492 / 0511's time-phased inputs as ABSENT, silently, wherever an install keeps a pre-163d1942
converter. What POLARIS's CPM / EVM numbers then show: UNVERIFIED here (not measured). A POLARIS item for the lead.

## (d) candidate (i) PROTOTYPE (scripts/proto_pin.py; identity = every file the JVM may load: classes/** + lib/*.jar, by
relative path + sha256, compared EXACTLY with a pin made from T's tracked tools/mpxj: 25 files, folder digest 6daad6a1…,
class db634566…): vendored copy MATCH; with MpxjToMspdi.java / setup.sh / lib/README.txt beside MATCH (not loaded);
July install REFUSE (class differs); 50b1d528 / 52d84aee / cef1c000 REFUSE; a jar swapped REFUSE; an extra jar REFUSE; an extra
classes/org/mpxj/Hack.class REFUSE; a jar renamed .JAR REFUSE (missing + extra on POSIX — Windows case: a premise).
Hashing the 17,546,688 B costs 16-19 ms (3.10, warm cache). CI never recompiles the class (grep workflows: no javac / setup.sh);
tools/mpxj/setup.sh DOES (javac without --release + mvn copy) -> a developer's rebuilt converter would be refused (named).

## DONE 16:11Z — wrote notes/CONV-DESIGN.md (measurements M1-M6, candidates table, design D1-D5, premises P1-P14, tests T1-T9 +
mutants, README/ADR sentences, Q1-Q9). Recommended: (iv) strict sha256 pin on the 25 loaded files + naming (page file card,
console per conversion and at start). Restore route NOT closed by it (separate item, Q6). POLARIS same class measured (Q8).
NEXT (not mine): the attacker (CONV-A) refutes P1-P14 by executed probes; the fold writes CONV-DESIGN-v2.md.
UNVERIFIED: Windows (case rule, cold hashing time, real paths); the operator's own file (not in this container); what POLARIS's
CPM / EVM figures show with the July converter; whether MS Project's own Save-As-XML carries TimephasedData (P10 of DESIGN-v2).
SCRATCH (gone with the container): scripts/drive.py, census.py, run_census.py, asgwork.py, proto_pin.py, convert_all.sh;
conv/{old,new}/*.xml (29 + 29); run/{old,new,prec} layouts; hist/<sha>/ classes.
