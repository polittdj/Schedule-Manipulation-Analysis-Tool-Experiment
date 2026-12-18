# ADR-0573 — LODESTAR converts a .mpp only with the converter it was built with, checks its 25 files byte for byte before each conversion, and names the converter that ran (lane CONV, LAW 2)

> DRAFT by STAGE-F-DRAFT, 2026-12-18. #738 carries NO ADR for lane CONV (`git diff --name-status origin/main HEAD --
> docs/adr` empty; the lane is commit ace4c94). Number: after lane RS's draft (CONV was built first; the lead may swap
> 0572 / 0573 so the numbers follow the build order).

**Status:** Accepted · **Date:** 2026-12-18 · **Extends:** ADR-0553 (the product's converter and Java are judged and run
as one path), ADR-0556 (the Java lookup looks only in folders named by an absolute path) · **Rulings:** R-131 … R-136,
R-138, R-139 (Q1-Q13), R-142, R-143, R-146, R-147, R-156 … R-159 · **Version:** LODESTAR {{LODESTAR_VERSION}} /
package {{PKG_VERSION}}

## Context — the hole, measured

A TEST build (2026-12-11) handed to the operator WITHOUT its `mpxj` folder converted their `.mpp` with an installed
POLARIS's July converter, which writes no TimephasedData (work records). C' then read every task as "no work blocks"
and shaded four bars (UIDs 6997, 5541, 5540, 5543) across their recorded stops with no notice — on a real machine, in a
real deck (R-131 … R-135). Across the committed population the July converter shades 170 bars silently (DESIGN-v2 §6,
M1-M3, re-measured by the attacker's own code). Nothing on the page or the console said which converter ran.

## Decision (CONV-DESIGN-v2 §3, ruled R-139)

- **D1 the pin:** `lodestar/mpp_bridge.py` carries `{relative path: sha256}` literals for the 25 files the JVM loads
  (`classes/MpxjToMspdi.class` + the 24 `lib/*.jar`; tools/mpxj at 163d1942, MPXJ 16.2.0; the class = `javac --release 17`
  of the tracked source, reproducible byte for byte). Hashing by a `read()` loop (no `hashlib.file_digest`: Python 3.10).
- **D2 the search:** today's order (pins first, then the converter places); for each candidate, today's checks first
  (each still STOPS the search with today's sentence — order kept, L5), then the identity (the loaded set equal to the
  pin's 25 under the platform's case rule, each sha256 equal). A PINNED folder that differs is refused by name; an
  unpinned one is PASSED OVER and named in the final refusal with the one fix: "Keep the mpxj folder that came with
  LODESTAR beside LODESTAR.pyz." (tree :329). A passed-over converter is only read, never run, changed or removed.
- **D3 / D4 naming, page and console only:** "Read with the .mpp converter at <path> (MpxjToMspdi.class sha256 <16 hex>…),
  the converter this LODESTAR was built with." on the file card and the Compare slot line while the schedule is held; one
  console line per conversion; one at start. Never in a PPTX / PDF / Excel / record / `doc.notes` / the page's JSON block
  (a path can hold the account name: LAW 1).
- **D5 the lockstep:** a test recomputes the 25 digests from the TRACKED `tools/mpxj` and requires the pin equal.

## What was measured

| Agent | Model | What |
| --- | --- | --- |
| CONV-D / CONV-A / CONV-F | Opus | 14 premises attacked; P1 SURVIVED 29 / 29 (all MPP14); P3 FELL as worded (below); P9 resolved by reading; `strace` of a conversion: 0 network connections (CONV-DESIGN-v2 §1) |
| CONV-B (builder) | Opus | built (R-143) |
| CONV-V1 (first verifier) | **Opus** (Fable spent until 2026-12-17 05:00Z — ADR-0564 NOT met) | the REAL July class (42d92dc9) in the install root shades 6997 / 5541 / 5540 / 5543 silently on daee665 and is refused BY NAME on T; ours: unshaded + notice + card names db634566; census 5340 / 166 / 4, 0 of 72 differ, 3.10 == 3.13; M1-M15 and V1a-V8 red by name; F1 PRODUCT (two lib names on one `normcase` key) fixed (R-143) |
| CONV-FIX1 / CONV-RV1 | Opus / Opus | 34 mutants red except MF1b (equivalent) and RV3 (no effect); 29 of 29 conversions by db634566; the 5 browser files green (R-146) |
| CONV-V2 (second verifier) | **Opus** (Fable spent) | base daee665 runs July silently (9 Done parts); T + mpxj/ names db634566 on start line / card / Compare slot / console; no export or JSON leak; T without mpxj/ refuses by name with 0 JVM starts; P1-P11: no silent route; 0 PRODUCT (R-146) |
| CONV-FIX2 / CONV-RV2 | Opus / Opus | 48 mutants + M9 red except MF1b / RV3 (equivalent); X3 fixed by the lead (tests only): pin file 58 passed (R-147) |
| Lead (carry-in ace4c94) | — | an independent carry-in review (byte-identical to the verified patch; 4 moved asserts, each by ruling) and a built-archive probe as the operator (refused by name without mpxj/, 0 JVM starts) (commit message) |
| **The operator, Windows** (second TEST build) | — | the console: "The .mpp converter is C:\Users\…\LODESTAR-TEST-CONV\mpxj (MpxjToMspdi.class sha256 db634566a65ad7e1…), the converter this LODESTAR was built with."; the Large Test File's deck in real PowerPoint: exactly 4 Done-part shapes, NONE on 6997 / 5541 / 5540 / 5543 (R-158, R-159) |

## What fell (QC-3)

- **P3 "what the JVM loads == the hashed set"** FELL as worded: `-Xbootclasspath/a:<old classes>` in `JAVA_TOOL_OPTIONS` /
  `_JAVA_OPTIONS` / `JDK_JAVA_OPTIONS` makes the JVM load the OLD class; every such run failed LOUDLY (rc 1) and is refused
  by name. Restated: "with no JVM option from the environment, the JVM loads MpxjToMspdi and MPXJ only from the 25 hashed
  files". The README says "checks the 25 files", never "guarantees what Java runs".
- **P1 narrowed**: proven for MPP14 only (MS Project 2010+); MPP8/9/12 unmeasured.
- **P4 narrowed**: the hash-to-load gap spans `java -version`; on Windows no owner / ACL check.
- **CONV-V1 F1** (two lib names on one normcase key -> one never hashed, folder judged ours): fixed — any second name on
  one key is a difference.
- **"An identity check before today's checks"** rejected (Q3b): it would change what today's search tests mean.

## DISCLOSED LIMITS (DESIGN-v2 §6 (a)-(f), as ruled)

(a) a converter rebuilt with `tools/mpxj/setup.sh` / `setup.ps1` (no `--release 17`: a Java-21-only class) is refused (Q12:
the setup scripts are POLARIS backlog); (b) an mpxj folder beside LODESTAR that is incomplete or open to other users is
reported, not skipped, even when a good one exists elsewhere (L5, Q3b); (c) Java options in the environment
(`JAVA_TOOL_OPTIONS`, `JDK_JAVA_OPTIONS`, `_JAVA_OPTIONS`) are not judged (Q10); `-javaagent`, `--patch-module`,
`-Djava.system.class.loader` UNVERIFIED; (d) measured on files saved by MS Project 2010 or later (.mpp format 14) only —
the operator has loaded none older (R-142 (2)); (e) a restored deck's shading is the shading of the LODESTAR that made it
(lane RS says so on the page); (f) on Windows the converter folder is protected only by where it is (no owner check;
Q13). Also: CONV-V1 N1 (window 251-289 ms), N3 (`/api/state` + the banner carry paths, page only, as refusals did
before), N5 (a loop link under classes: harmless) — accepted (R-143); CONV-RV2 X2 (a hidden entry under classes
skipped): a NOTE — no JVM lookup uses a hidden name (R-147).

## Default words, the operator's to change

The card / console sentence ("Read with the .mpp converter at …, the converter this LODESTAR was built with."), the final
refusal's fix ("Keep the mpxj folder that came with LODESTAR beside LODESTAR.pyz."), the README paragraph (DESIGN-v2 §6).

## POLARIS behaviour changes

None in code: POLARIS's importer is untouched. RECORDED (R-139 Q8, R-142, R-156, R-157): the operator's installed POLARIS
(`AppData\Local\ScheduleForensics`) runs the July converter, so any POLARIS figure made with it is suspect until
measured; POLARIS's Java lookup returns `JAVA_HOME` without asking its version (their Temurin 11 could not load the
Java-17 class; `SF_JAVA` = Zulu 22 fixed it, "that fixed Polaris", R-157). Both are ONE POLARIS item from `main` after
2.5.0 (POLARIS paused, R-142).

## UNVERIFIED

- R-138's install-root scan (skip Java 11, find Zulu 22) on Windows: the operator's `SF_JAVA` pin is taken first, so it
  was not exercised (R-157, R-158).
- MPP8/9/12 conversions; Windows cold hashing under an on-access scanner.
