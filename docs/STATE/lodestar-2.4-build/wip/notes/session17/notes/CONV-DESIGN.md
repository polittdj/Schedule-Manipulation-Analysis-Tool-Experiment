# CONV-DESIGN — the converter hole (lane CONV, LAW 2 / NUMBERS; R-132, R-134, R-135). Designer CONV-D, Opus 5.5, 2026-12-11.
Measured on #738's head daee665 (T = $B/wt/b738, read-only; work in $B/scratch/CONV-D — GONE with the container: every number
that matters is below and in notes/CONV-D.md). Python 3.10.20 -I (and 3.13 where said); OpenJDK 21 (/usr/bin/java).
Nothing is built. Every line is TESTIMONY until the attacker re-measures it.

## 1. The measurements (commands in notes/CONV-D.md; scripts re-creatable from their descriptions there)

M1 — THE HOLE, RED ON THE HEAD. Archive built from T by `build_lodestar.build()` into scratch: 1,931,148 B, 59 members,
sha256 31b29c4d…627d == T's tracked pyz. Run as its own process (`python3.10 -I LODESTAR.pyz --no-browser --no-shortcut`,
HOME / TMPDIR in scratch), the twin `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` posted to /onepager/upload, lane Text29 /
include Flag18, the page and /export/pptx/onepager read:
- OLD layout (LODESTAR.pyz alone; `~/.local/share/ScheduleForensics/tools/mpxj` = class of 42d92dc9 + the lib):
  notice [] · "Done part" shapes 9 (6997, 5541, 5540, 5543 among them) · the page and console name no converter.
- NEW layout (the vendored mpxj beside LODESTAR.pyz): notice "4 bars are drawn without shading …", Unique ID 6997, 5541, 5540,
  5543 · Done parts 5. Same under 3.13; decks byte-identical 3.10 == 3.13.

M2 — THE CLASS IN THE WILD (gh API history of tools/mpxj/classes/MpxjToMspdi.class; the .java at each commit):
| commit | date | class sha256 | major | writes TimephasedData |
| 163d1942 | 2026-09-15 | db634566a65ad7e1… | 61 | YES (the current, vendored) |
| 42d92dc9 | 2026-07-16 | 1a2c05dc0d4e038a… | 61 | no (operator's installed POLARIS, R-135) |
| cef1c000 | 2026-07-14 | 830b17ab0d7af4dd… | 61 | no |
| 50b1d528 | 2026-07-07 | 3c845c6927c02d9c… | 61 | no (operator's SMAT-SANDBOX) |
| 52d84aee | 2026-05-25 | 5354d85e414c1a57… | 65 (Java 21) | no |
`tools/mpxj/lib` (24 jars): git blob SHAs IDENTICAL at all five commits and at the head. The installers do not embed the
converter (ADR-0299); template.ps1 §3b KEEPS an installed converter on every upgrade ("existing copy kept") — so an installed
POLARIS never leaves the converter it was first given.

M3 — THE SIGNAL, AND WHO A READER-SIDE RULE WOULD HIT (29 tracked .mpp, each converted by BOTH converters; 42 tracked MSPDI;
my own ElementTree parse, then the archive's reader + `_shading` / `unshaded_why` under 3.10):
- Twin: the OLD XML equals the NEW XML with every <TimephasedData> element deleted, byte for byte (only <CurrentDate>, the
  conversion clock, differs). OLD: 0 TimephasedData of 2,115 bookings; NEW: 5,158.
- NEW, 29 .mpp: TimephasedData > 0 in 29 / 29; progress tasks 5,518 — 5,441 with Type 1/2 blocks, 77 booked with NO block
  (11 per Large-Test-File-family file: complete, fixed-duration, an unassigned booking with no Work), 0 unbooked.
  C' counts: shaded 5,340 · unshaded STOPPED 166 · WITHHELD 4.
- OLD, 29 .mpp: TimephasedData 0 in 29 / 29 (26 of them have progress). C': shaded 5,510 · unshaded 0. So on the committed
  population the old converter shades 170 bar-instances SILENTLY across a stop or a withheld record.
- A per-BOOKING signal FELL: the vendored converter too leaves bookings with Work > 0 and no blocks (twin: 266). Only the
  WHOLE-DOCUMENT absence separates the converters.
- 42 tracked MSPDI: 24 carry progress and NO TimephasedData at all (the six 00_REFERENCE_INTAKE/mpp/*.xml, EVM1/2,
  commercial_construction, TP1-TP5 — the last with no bookings at all). That is the class (4) protects on the .xml door.

M4 — THE RESTORE ROUTE (R-133 (a)). Pre-C' archive = f258dcdc's tracked pyz (1,860,692 B, sha da5aeb8b…, no `unshaded_why`):
pre-C' + vendored converter on the twin -> 9 Done parts; that deck restored by the HEAD's archive -> 9 Done parts, no notice;
the HEAD+July deck restored -> 9, no notice; control (HEAD+vendored deck) -> 5. A format-4 record carries no build identity
and no "work records were read" mark, so no reading of a record can tell these apart. The bridge cannot close this route.

M5 — POLARIS HAS THE SAME CLASS (measured, not fixed): T's `importers.mspdi.parse_mspdi` on OLD vs NEW XML —
Hard_File_updated3: leveling-split pieces 4 -> 0, baseline-cost series 86 -> 0, performed-work records 99 -> 0 (of 110
bookings); twin: split pieces 8 -> 0, performed-work records 191 -> 0 (of 197). POLARIS's importer fingerprints nothing.
What its CPM / EVM figures then show: UNVERIFIED (not run).

M6 — THE PIN, PROTOTYPED (scripts/proto_pin.py; identity = every file the JVM may load, `classes/**` + `lib/*.jar` any case,
by relative path + sha256, equal EXACTLY to a pin made from T's tools/mpxj: 25 files, folder digest 6daad6a1…): the vendored
copy MATCH; plus .java / setup.sh / lib/README.txt beside it MATCH (not loaded); the July install REFUSE (class); the three
older classes REFUSE; one jar swapped REFUSE; an extra jar REFUSE; an extra classes/org/mpxj/Hack.class REFUSE; a jar renamed
`.JAR` REFUSE on POSIX (missing + extra). Cost: 17,546,688 B hashed in 16-19 ms (3.10, warm). CI never recompiles the class
(no javac / setup.sh in .github/workflows); `tools/mpxj/setup.sh` does (javac without --release, mvn copy).

## 2. Candidates, each measured
| | (1) never silent | (2) names it | (3) today's reading, right converter | (4) no new refusal / withhold of a TRUE no-record file | (5) POLARIS's untouched | cost |
| (i) PIN: accept only the 25 files this LODESTAR was built with | YES: M1's July install refused before it runs; 4 / 4 historic classes refused (M6) | needs the same digests anyway | YES trivially: the reader is not touched; census = M3 NEW | YES: judges the converter, never the file; 0 committed files refused | read (hashed) only | ~20 ms / conversion; a literal table + a lockstep test; ONE fixture seam in the bridge tests (`Machine.mpxj`, 96 uses); a dev's setup.sh rebuild is refused |
| (ii) the converter states what it writes (a version / marker) | old ones cannot answer -> refused (same verdict) | partly | YES | YES | NO: MpxjToMspdi.java + class change -> POLARIS's tools/mpxj, mpxj_ref, manifest, 9 installers, MPXJ_W provenance | large; a NEWER converter that claims the marker passes untested |
| (ii') bridge checks its OUTPUT: no <TimephasedData> anywhere while a booking has work | old 29 / 29 refused; vendored 0 / 29 | no | YES | UNMEASURED risk: a genuine .mpp with no time-phased work at all would be refused (none committed) | read only | small; misses a converter that writes SOME blocks |
| (iii) reader withholds (doc-level: converted, no TPD, progress) | old 26 / 29 files withheld + page says why | no | YES on .mpp (0 / 29 fire) | .mpp: yes; .xml door: 24 / 42 tracked files would be newly withheld (forbidden by (4) unless ruled); per-TASK variant: 77 over-withholds on the vendored population | yes | reader + web + words; names nothing |
| (iv) (i) + naming [RECOMMENDED] | YES | YES | YES | YES | YES | as (i) + a page line + console lines |

## 3. The recommended design (iv): a fingerprint PIN on the converter, and the page and console NAME it
D1. `lodestar/mpp_bridge.py` carries the PIN as literals: `{relative path: sha256}` for the 25 files the JVM loads from the
    vendored converter (`classes/MpxjToMspdi.class` + the 24 `lib/*.jar`), with its provenance (tools/mpxj at 163d1942, MPXJ
    16.2.0) in the comment; and the folder digest (sha256 over the sorted `path\0sha\n` lines). No new archive member.
D2. `_find_mpxj` judges each candidate as today (ownership, `_loaded_from`), THEN its identity: the set of loaded FILES
    (names compared under the platform's case rule) and each one's sha256 must equal the pin exactly — nothing missing, nothing
    extra, nothing different. A PINNED folder (LODESTAR_MPXJ, SF_MPXJ_HOME) that differs is REFUSED by name — the pin is the
    answer, nothing after it is tried (today's rule). An UNPINNED candidate that differs is PASSED OVER and the search goes
    on (only a byte-identical converter can ever run, so the order cannot change an output); when none matches, the refusal
    names each converter passed over, its path and its class's sha256 (16 hex), and the one fix: "Keep the mpxj folder that
    came with LODESTAR beside LODESTAR.pyz." The other converter is only read: never run, changed or removed (acceptance 5).
    ORDER KEPT: today's refusals of a found folder (another user can change it, no jar, a ':' in its path, unreadable) still
    STOP the search as now — only an IDENTITY mismatch is passed over, so no existing search test changes meaning (attack it).
D3. `Capability` gains `fingerprint: str = ""` (the class's sha256) — positional constructions in tests stay valid; `convert`
    keeps `-> bytes` (test_lodestar_server :2006 pins it); a sibling (e.g. `convert_named`) returns the bytes AND the converter
    used (path, class sha256); `intake.read` passes the latter to the page seam. The builder maps the seam and STOPS if it
    needs a field on `OnePagerDoc` that reaches the record / exports.
D4. NAMED, never exported (LAW 1: a path, hex — no schedule content; but a path can hold the account name): (a) the studio
    page's file card for a document read from a .mpp: "Read with the .mpp converter at <path> (MpxjToMspdi.class sha256
    <16 hex>…), the converter this LODESTAR was built with."; (b) the console, one line per conversion, the same words;
    (c) the console at start: the converter that WOULD be used (`_find_mpxj` only — no Java asked, no JVM), or why none.
    Never in the PPTX / PDF / Excel / record / doc.notes (grep every member, as test_lodestar_stopped_tasks does).
D5. The lockstep: a test recomputes the 25 digests from the tracked `tools/mpxj` and requires the pin equal (red on a copy
    with one jar byte changed). The pin and tools/mpxj then move together, or CI is red.

## 4. Premises the design rests on (the attacker's targets)
P1 Which converter runs decides whether TimephasedData is written, and the vendored 25 files write it on every committed .mpp
   (29 / 29, M3). P2 Every historic converter differs from the pin (5 distinct class sha256, M2/M6). P3 What the JVM loads from a
   converter folder is exactly `_loaded_from`'s set (no manifest Class-Path; nothing else on `-cp`); hashing that set is hashing
   the converter. P4 Between the hash and the JVM's load only this user (or root) can change those files (the ownership rule
   already requires it) — the gap is the user's own. P5 Under the pin no committed file reads differently (no reader change;
   census = M3 NEW: 5,340 / 166 / 4) on 3.10 and 3.13. P6 No file is newly refused or withheld: the pin judges the converter,
   never the file; the .xml door is untouched. P7 A checkout's tools/mpxj equals the pin (CI never recompiles); a dev rebuild is
   refused BY NAME (named consequence). P8 Windows: the same 25 names, compared under normcase, survive the release zip and an
   install copy (UNVERIFIED: no Windows host). P9 Naming carries no schedule content and reaches no export. P10 Passing over a
   non-matching unpinned converter cannot change an output (only an identical one runs). P11 No operator relies on a pin to a
   different converter (R-135: none set). P12 Hashing ~17.5 MB per conversion is negligible (16-19 ms warm; cold Windows
   UNVERIFIED). P13 The hand-over's mpxj folder is byte-identical to tools/mpxj (a lead check at every hand-over). P14 std-lib
   (hashlib) only, Python 3.10 syntax.

## 5. Tests the builder owes (red first on T, green after) and mutants (each red BY NAME, in copies)
T1 the operator's case (fake java, POSIX): nothing beside LODESTAR, the install root holds a converter whose class differs ->
   capability refused, the sentence names that path, its class sha256 and the fix. RED on T (today: available).
T2 through the real server route: that install-root converter "converts" to the committed twin XML with every
   <TimephasedData> removed IN TEST CODE (no new fixture file, R-83 L8) — on T the page draws the four bars shaded with no
   notice (the hole, red); after: the upload is refused by name, nothing drawn.
T3 the lockstep (D5). T4 the page names the converter after a .mpp upload; no export member and no record carries the path or
   the digest. T5 the console line per conversion and at start. T6 an extra jar, an extra class file, a swapped jar, a missing
   jar, a `.JAR` rename (POSIX) -> each refused, each named. T7 LODESTAR_MPXJ at a non-matching converter -> refused, nothing
   else tried; at a byte-identical COPY -> used. T8 a non-matching converter beside LODESTAR.pyz and a matching one in the
   install root -> the matching one used and named; none matching -> every one passed over named. T9 the pin code under 3.10.
   Real Java (needs_java): the vendored converter still converts Project5 to the committed golden (existing test, untouched).
FIXTURE MOVE BY NAME (a lead note): `Machine.mpxj` (tests/lodestar/test_lodestar_mpp_bridge.py) makes ITS fake converter the
pin (monkeypatch the pin to the fake's own digests) — 96 uses keep testing what they test; no assert changes.
MUTANTS: the identity check removed (T1, T2); class only, jars not hashed (T6 swapped jar); extra files ignored (T6); names
compared case-blind on POSIX (T6 .JAR); unpinned search stops at the first mismatch instead of passing over (T8); a mismatched
PIN passed over instead of refused (T7); the page line dropped (T4); the path leaking into an export (T4); the lockstep test
reading the pin instead of tools/mpxj (T3).

## 6. README / ADR sentences (defaults; the operator's to change at close-out)
README: "LODESTAR converts a .mpp only with the converter it was built with — the mpxj folder that comes with LODESTAR.pyz.
Before each conversion it checks all 25 files of that folder byte for byte. A converter from an installed POLARIS, or any
other copy of the tools, is used only if it is exactly the same; otherwise LODESTAR refuses the .mpp and says where it looked.
The page says which converter read your file." Limits: a converter rebuilt with tools/mpxj/setup.sh is refused; a restored
deck's shading is the shading of the LODESTAR that made it (M4).
ADR: the hole as measured (R-132 … R-135, M1-M3: 170 bars of the committed population shaded silently by the July
converter); the pin and why not (ii) / (iii); POLARIS's same class left to its own item (M5); every check of this lane ran on
Opus only (Fable spent until 2026-12-17).

## 7. Questions the lead must rule (each with the designer's recommendation)
Q1 Build (iv) = the strict pin + naming? RECOMMEND YES.
Q2 A pin variable (LODESTAR_MPXJ / SF_MPXJ_HOME) naming a non-matching converter: REFUSED? RECOMMEND YES (strict; R-135: no pin
   set on the operator's machine). (The alternative — run it and name it "not the converter this LODESTAR was built with" —
   needs (ii') as its safety net.)
Q3 An unpinned non-matching converter is PASSED OVER and the search continues? RECOMMEND YES (refusal names each passed over).
Q4 The pin as literals in mpp_bridge.py + the lockstep test (no new archive member, no build-time generation)? RECOMMEND YES.
Q5 Naming on the page's file card, one console line per conversion, one at start (no JVM)? RECOMMEND YES, all three.
Q6 The restore route (M4) is NOT closed by this design: a separate small item — a PAGE-ONLY sentence whenever a restored record
   carries done parts ("These bars are shaded as the deck you restored shaded them; LODESTAR has not read this schedule's work
   records — load the .mpp to see where work stopped."), no record change? RECOMMEND YES for 2.5.0; and the operator told to
   discard decks made by the 2026-12-11 TEST build (made with the July converter).
Q7 The .xml door (24 tracked files carry progress and no work records): a PAGE-ONLY sentence, no withholding (keeps (4))?
   RECOMMEND defer (the operator never loads .xml, R-84 (4)); record it with that future requirement.
Q8 POLARIS's same hole (M5) + the installer that never refreshes an installed converter: its own POLARIS item from main after
   2.5.0? RECOMMEND YES; tell the operator now that their installed POLARIS (AppData\Local\ScheduleForensics) runs the July
   converter, so its leveling splits and time-phased EVM inputs are not read.
Q9 Add (ii') as defence in depth? RECOMMEND NO (an unmeasured over-refusal premise; the strict pin already guarantees the
   tested converter).
