# CONV-DESIGN-v2 — the converter hole (lane CONV, LAW 2 / NUMBERS; R-132, R-134, R-135). FOLD CONV-F, Opus 5.5, 2026-12-11.
v1 = notes/CONV-DESIGN.md (designer CONV-D). Attack = notes/CONV-A.md (CONV-A; CONV-ATTACK.md points there). Fold notes =
notes/CONV-F.md. Head #738 daee665 (T = $B/wt/b738, read-only). NOTHING IS BUILT: the lead rules on §7 first.
Every agent of this lane ran on Opus 5.5; Fable is spent until 2026-12-17 05:00Z. ADR-0564's Fable verifier is NOT met here.

## 0. Verdict of the fold
v1's design (iv) — a strict sha256 PIN on the converter files the JVM loads, and NAMING the converter on the page and the
console — STANDS. The attack re-measured its numbers with independent code and none of its 14 premises fell in a way that
reopens the choice. One premise fell as worded (P3), five were narrowed, and one risk (P9) is resolved here by reading the
tree. What changed is §1; the design as it now stands is §3; the lead's questions are §7 (Q1-Q9 carried, Q10-Q13 new).

## 1. What the attack changed (premise by premise; printed lines are in CONV-A.md and CONV-F.md)
| P | v1 | attack | v2 |
| P1 the vendored converter writes TimephasedData (TPD) on every committed .mpp | M3 | SURVIVED on 29/29 (own code: "new 29 files; TPD>0 in 29"; "old==new-minus-TPD: 29 same, 0 differ"). LIMIT: all 29 are MPP14 (CompObj) | NARROWED: proven for MPP14 only. MPP8/9/12 (MS Project 2007 and older), which the intake also converts, are UNMEASURED: if MPXJ writes no TPD for one, C' shades it silently — the same hole through the FILE FORMAT, which the pin cannot see. Named limit; Q11. |
| P2 every historic class differs from the pin | 5 classes | SURVIVED, wider: the heads of all 23 remote branches hold only 3 blobs, each one of the five | unchanged |
| P3 what the JVM loads == `_loaded_from`'s set | — | FELL AS WORDED: `-Xbootclasspath/a:<old classes>` in JAVA_TOOL_OPTIONS / _JAVA_OPTIONS / JDK_JAVA_OPTIONS makes the JVM load the OLD class (`-verbose:class`: "MpxjToMspdi source: …/old_mpxj/classes"); every such run failed LOUDLY (rc 1: NoClassDefFoundError; with the jars too, ExceptionInInitializerError) -> the bridge refuses by name. CLASSPATH and `--class-path` in JDK_JAVA_OPTIONS are overridden by `-cp` (TPD 320 = baseline) | RESTATED: "with no JVM option from the environment, the JVM loads MpxjToMspdi and MPXJ only from the 25 hashed files". The environment's JVM options are the bridge's EXISTING named limit (mpp_bridge "Stated limitations": the runtime and JAVA_TOOL_OPTIONS / JDK_JAVA_OPTIONS / _JAVA_OPTIONS are not judged). No silent route was found; NOT measured: `-javaagent`, `--patch-module`, `-Djava.system.class.loader` (UNVERIFIED). The README must say "checks the 25 files", never "guarantees what Java runs". Q10. |
| P4 between hash and load only this user can change the files | — | SURVIVED on POSIX by the ownership rule (read; not raced). Windows: no owner / ACL check at all | NARROWED: the gap is real and not tiny — `convert()` hashes inside `capability()`, which also runs `java -version`, before the private folder and the JVM. On Windows it is the existing "places alone protect" limit. Named; Q13. |
| P5 no committed file reads differently | census | SURVIVED (own census on T's archive 31b29c4d, 3.10 -I: "shaded 5340 stopped 166 withheld 4") | unchanged (the reader is not touched) |
| P6 no file newly refused / withheld | — | SURVIVED ("TPD==0 & progress 0" with the vendored converter; the pin reads no schedule) | unchanged |
| P7 checkout == pin; a dev rebuild is refused | — | SURVIVED + refined: `javac --release 17` of T's .java reproduces db634566 byte for byte; setup.sh / setup.ps1's javac (no --release) gives 9e959d86 (major 65, Java-21-only) -> refused | the pin is reproducible from source. setup.sh's own build (a Java-21-only class that would not run on Java 17-20) is a defect of `tools/mpxj/**` — not LODESTAR's to edit (STAGE-RULES): Q12. |
| P8 Windows names / release zip / install copy | — | git archive (plain, autocrlf tar, zip) MATCH x3; the installer manifest == T's tools/mpxj 28/28; `git ls-files --eol`: class + jars binary | unchanged; Windows itself UNVERIFIED |
| P9 naming carries no content and reaches no export | — | NOT TESTABLE; RISK: the file card is built from OnePagerDoc, "no page-only per-slot seam" | RESOLVED BY READING (CONV-F): a page-only seam EXISTS — `OnePagerDoc.schedule`, the held Schedule (`compare=False, hash=False, repr=False`), which `unshaded_named` / `left_out_named` already use page-only; it is None after a restore and released past MAX_HELD = 4; `schedule_digest` hashes the UPLOADED bytes, so a field on the held Schedule moves no digest; `card_line` / `slot_line` are called only by the studio page. RISK left for the builder's map: `compare_json` does `asdict(CompareDoc)` into the page's JSON block — show a CompareDoc never holds a Schedule. See D3 / D4. |
| P10 passing over a non-matching converter cannot change an output | — | SURVIVED for identity. NOTE L5: an earlier candidate refused for another reason (incomplete lib, foreign writer, ':' in path, unreadable) STILL stops the search before a matching one later in the order (loud) | KEPT AS DESIGNED (ORDER KEPT, existing search tests keep their meaning); L5 is a LOUD over-refusal, named in the README; pinned by a new test (T10). Q3b. |
| P11 no operator relies on a pin to another converter | — | SURVIVED (R-135: none set; no installer persists LODESTAR_MPXJ / SF_MPXJ_HOME: grep 0) | unchanged |
| P12 hashing is negligible | 16-19 ms | SURVIVED: 16-17 ms warm, 30-37 ms after page-cache eviction; Windows + an on-access scanner UNVERIFIED | unchanged |
| P13 the hand-over's mpxj folder == tools/mpxj | — | a PROCESS premise; the 2026-12-11 TEST build was handed with NO folder | with the pin a missing folder is LOUD (the install root's July converter is refused); the lead's hand-over check stays |
| P14 std-lib, 3.10 syntax | — | SURVIVED with a TRAP: `hashlib.file_digest` does not exist on 3.10 | the builder hashes with a `read()` loop (the attack's prototype does) |
ALSO SETTLED (CONV-F, executed): the converter path opens NO network connection — `strace -f -e trace=connect,socket` of one
conversion (T's vendored converter, Project5.mpp, the environment the bridge passes): rc 0, TPD lines 640, connect() 2, both
AF_UNIX to /var/run/nscd/socket (ENOENT, a local name lookup), AF_INET sockets 2, connected 0. The proxy refused 6 connections
to www.google.com:443 during that run while a FULL Chromium of another chain was running (pid 9245) — CONV-A's untraced
refusals are that class (R-98 N6), not this lane's. The census's Python processes were NOT traced (UNVERIFIED, low risk).

## 2. Candidates (v1 §2's table stands; the attack moved no verdict)
(i) the pin alone closes acceptance (1), (3)-(5); (iv) = (i) + naming closes all five. (ii) needs a converter change (POLARIS's
tools/mpxj, manifest, 9 installers). (ii') an output check has an unmeasured over-refusal premise and misses a converter that
writes SOME blocks. (iii) a reader-side withhold newly unshades 24 of 42 tracked MSPDI on the .xml door (forbidden by (4)).

## 3. The design, as folded
D1 (unchanged) `lodestar/mpp_bridge.py` carries the PIN as literals — `{relative path: sha256}` for the 25 files the JVM loads
   (`classes/MpxjToMspdi.class` + the 24 `lib/*.jar`), provenance in the comment (tools/mpxj at 163d1942, MPXJ 16.2.0; the
   class = `javac --release 17` of MpxjToMspdi.java against lib/), and the folder digest. No new archive member. Hashing by a
   `read()` loop (no `hashlib.file_digest`: 3.10).
D2 (made exact) `_find_mpxj` becomes a LOOP over today's order (pins first; then `_converter_places()`). For each candidate that
   holds classes/MpxjToMspdi.class: today's checks in today's order (':' in the path, lib unreadable, no jar, foreign writer) —
   each still STOPS the search with today's sentence (ORDER KEPT; L5 named); THEN the identity: the set `_loaded_from` gives,
   as relative names compared under the platform's case rule (`os.path.normcase`), must equal the pin's 25 exactly, and each
   file's sha256 must equal its literal. A PINNED folder that differs is REFUSED by name (nothing else is tried — today's pin
   rule). An UNPINNED candidate that differs is PASSED OVER and the loop goes on. When none is used, the refusal names each
   passed-over converter (its path and its class's sha256, 16 hex) and the one fix: "Keep the mpxj folder that came with
   LODESTAR beside LODESTAR.pyz." A passed-over converter is only read: never run, changed or removed (acceptance 5).
D3 (seam named) `Capability` gains a LAST field `fingerprint: str = ""` (the class's sha256; positional constructions stay
   valid). `convert` keeps `-> bytes` (pinned at test_lodestar_server ~:2006); a sibling returns the bytes AND (path, class
   sha256); `intake.read` attaches them to the held Schedule as a LAST field with a default (e.g. `converted_by`), set only for
   a .mpp. The page reads it from `doc.schedule`; no writer reads it. BUILDER'S MAP FIRST, and STOP if: any writer, the record,
   `doc.notes`, a repr, or `asdict(CompareDoc)` would carry it; or the field needs `OnePagerDoc` itself to change.
D4 (unchanged words, seam now named) NAMED, never exported (a path can hold the account name: LAW 1 keeps it page / console
   only): (a) the file card (and a Compare slot's line) of a document read from a .mpp, while its schedule is held: "Read with
   the .mpp converter at <path> (MpxjToMspdi.class sha256 <16 hex>…), the converter this LODESTAR was built with."; after a
   restore or a release (no schedule held) the card says nothing of a converter — as the unshaded notice does (R-90 (4));
   (b) the console, one line per conversion; (c) the console at start: the converter that WOULD be used (`_find_mpxj` only, no
   JVM) or why none. Never in the PPTX / PDF / Excel / record / doc.notes / the page's JSON block.
D5 (unchanged) the lockstep: a test recomputes the 25 digests from the TRACKED tools/mpxj and requires the pin equal.

## 4. Premises v2 rests on (the builder's QC-3 re-attacks the ones marked *)
P1' the vendored converter writes TPD on every committed .mpp (29/29, all MPP14); older formats UNMEASURED*. P2 five historic
classes, all differ (and the branch heads hold no sixth). P3' with no environment JVM option, the JVM loads only the hashed
set*. P4' between the hash and the load only this user (POSIX) — Windows: places alone. P5-P6 as v1. P7' the pin = the
tracked files = `javac --release 17` of the tracked source. P8 Windows case / zip / install copy (UNVERIFIED on Windows).
P9' the held Schedule is page-only: no writer, record, repr or `asdict` reaches a field on it*. P10' identity mismatches are
passed over; every other refusal still stops the search (L5). P11-P14 as v1 (P14 with the read() loop).

## 5. Tests the builder owes (red first on T, green after) and mutants (each red BY NAME, in copies)
T1-T9 as v1 §5 (T1 the operator's case refused by name; T2 the server route: an install-root converter "converting" to the
twin XML with every TimephasedData removed IN TEST CODE draws the four bars shaded with no notice on T — red — and is refused
after; T3 the lockstep; T4 the page names it, no export / record / JSON block carries path or digest; T5 the console lines;
T6 extra / swapped / missing jar, extra class, `.JAR` on POSIX; T7 a pinned mismatch refused, a pinned byte-identical copy
used; T8 a mismatch beside LODESTAR + a match in the install root -> the match used and named; none -> each passed over named;
T9 the pin code under 3.10). NEW from the attack:
T10 (L5 pinned) an incomplete earlier converter + a matching one later -> refused with today's "incomplete" sentence (the order
    is the design's choice; the test makes changing it a decision, not an accident).
T11 (P9') after a restore, and after the schedule is released (MAX_HELD), the card names no converter; the page's JSON block
    (`compare_json`) carries neither path nor digest on Compare.
T12 (P3' limit, a NOTE test only if cheap) JAVA_TOOL_OPTIONS=-Xbootclasspath/a:<other classes> -> the conversion is refused
    by name (the loud route measured), never a silent success — needs_java; skip-free on CI (CI has Java).
FIXTURE MOVE BY NAME (lead note): `Machine.mpxj` (tests/lodestar/test_lodestar_mpp_bridge.py, 96 uses) monkeypatches the pin
to its fake converter's own digests; no assert changes.
MUTANTS (v1's nine, plus): identity checked BEFORE today's checks so an incomplete earlier folder is passed over (T10 red);
the card reading the converter from a field that survives a restore (T11 red); `normcase` dropped on Windows-simulated
compare (T6 / T8, where simulable).

## 6. README / ADR sentences (defaults; the operator's to change at close-out)
README: "LODESTAR converts a .mpp only with the converter it was built with — the mpxj folder that comes with LODESTAR.pyz.
Before each conversion it checks the 25 files of that folder that Java loads, byte for byte. A converter from an installed
POLARIS, or any other copy, is used only if it is exactly the same; otherwise LODESTAR refuses the .mpp and says where it
looked. The page says which converter read your file." Limits: (a) a converter rebuilt with tools/mpxj/setup.sh is refused;
(b) an mpxj folder beside LODESTAR that is incomplete or open to other users is reported, not skipped, even when a good one
exists elsewhere; (c) Java options set in your environment (JAVA_TOOL_OPTIONS, JDK_JAVA_OPTIONS, _JAVA_OPTIONS) are not
judged — LODESTAR checks the converter's files, not what such an option tells Java to load; (d) measured on files saved by
MS Project 2010 or later (.mpp format 14) only; (e) a restored deck's shading is the shading of the LODESTAR that made it;
(f) on Windows the converter folder is protected only by where it is (no owner check).
ADR: the hole as measured (R-132 … R-135; M1-M3: 170 bars of the committed population shaded silently by the July converter;
re-measured by the attacker's own code); the pin and why not (ii) / (ii') / (iii); P3's fall and the named limit; POLARIS's same
class left to its own item (M5); every check of this lane ran on Opus only (Fable spent until 2026-12-17).

## 7. Questions for the lead (recommendation after each)
Q1 Build (iv) = the strict pin + naming, as folded in §3? YES.
Q2 A pin variable naming a non-matching converter is REFUSED (nothing else tried)? YES.
Q3a An unpinned non-matching converter is PASSED OVER and named in a final refusal? YES.
Q3b (NEW, from L5) Every OTHER refusal of a found folder still stops the search (order kept; loud; T10)? YES — passing over
    those too would change what today's search tests mean, for a case that is already loud; README limit (b).
Q4 Pin as literals in mpp_bridge.py + the lockstep test (no new archive member)? YES.
Q5 Naming on the file card / Compare slot line via the held Schedule (P9'), one console line per conversion, one at start? YES;
    the builder STOPs if its map finds any writer, the record, a repr or `asdict(CompareDoc)` reaching the field.
Q6 The restore route (M4) is NOT closed by this design: a separate small item (a PAGE-ONLY sentence whenever a restored
    record carries done parts; no record change), and the operator told to discard decks made by the 2026-12-11 TEST build?
    YES for 2.5.0 (its own lane after CONV; it touches web/lodestar_studio.py, which CONV's D4 also touches — build after).
Q7 The .xml door (24 tracked MSPDI with progress and no work records): no change in 2.5.0, recorded with the operator's future
    ".xml from MS Project" requirement (R-84 (4))? YES (defer).
Q8 POLARIS's same hole (M5: its importer reads 0 split pieces / 0 performed-work records from July output) + the installer
    that never replaces an installed converter: its own POLARIS item from main after 2.5.0; tell the operator now that their
    installed POLARIS (AppData\Local\ScheduleForensics) runs the July converter? YES.
Q9 Add (ii') (an output check) as defence in depth? NO (unmeasured over-refusal; the pin already guarantees the tested
    converter).
Q10 (NEW, P3 fell) Refuse a conversion when JAVA_TOOL_OPTIONS / JDK_JAVA_OPTIONS / _JAVA_OPTIONS carry a class-loading option
    (-Xbootclasspath, -javaagent, --patch-module, …)? NO — named limit (c) only: every measured route failed loudly, the
    environment is the user's own (an attacker who sets it already runs code), and a corporate -javaagent would be refused
    for nothing. (The bridge's _JAVA_OPTIONS/java.io.tmpdir refusal is the precedent if the lead wants the strict answer.)
Q11 (NEW, P1 narrowed) Older .mpp formats (MPP8/9/12) are unmeasured: README limit (d) only, and ask the operator in one line
    whether they ever load a .mpp saved by MS Project 2007 or older? YES (no build: no committed file to be red on).
Q12 (NEW, P7) `tools/mpxj/setup.sh` / `setup.ps1` compile without `--release 17` (a Java-21-only class, refused by the pin and
    unrunnable on Java 17-20): a POLARIS backlog item with Q8 (tools/mpxj is not LODESTAR's to edit)? YES.
Q13 (NEW, P4) The hash-to-load gap (it spans `java -version`): named limit, no re-hash after the run? YES (POSIX: the
    ownership rule covers it; Windows: the existing "places alone protect" limit (f)).

## 8. UNVERIFIED (no agent of this lane could measure it)
Windows itself (case rule in the loop, `normcase`, cold hashing under an on-access scanner, real install paths, the operator's
Java 11 + Zulu 22 choice with the pin); MPP8/9/12 conversions; `-javaagent` / `--patch-module` / system-class-loader routes;
the operator's own file (not in this container); what POLARIS's CPM / EVM figures show with the July converter; whether MS
Project's own XML save carries TimephasedData; M4 and M5 were not re-run by the attacker (designer's testimony); the census's
Python processes were not traced for network (the converter's Java was: 0 connections).
