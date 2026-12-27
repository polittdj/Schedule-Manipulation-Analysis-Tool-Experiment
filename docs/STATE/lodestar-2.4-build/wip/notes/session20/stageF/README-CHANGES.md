# README-CHANGES — what `lodestar/README.md` should gain or change for LODESTAR 2.5.0 (draft, 2026-12-18)

Drafted by STAGE-F-DRAFT after reading `/home/user/b738/lodestar/README.md` WHOLE (224 lines, @ 781091f: lanes P, R1+R2
and DD carried; R3+R4 and the icon NOT carried). Line numbers are that tree's. Every proposed sentence is DEFAULT WORDS,
the operator's to change; each carries its evidence line. Sentences the README already says correctly are listed in §0
and NOT restated.

## 0. Already true on the tree — no change (checked against the code / rulings)

- The data-date rule: :14-22 (status date, CURRENT's on Compare, typed wins on both pages, "File's status date" puts it
  back, typing today pins it — R-178, R-180 F8), :30-34 (Swap moves whose status date; the reversed-roles warning —
  R-178 answer 3), :62-66 (an export records only the drawn status date; no alert after a restore; `unrecorded` —
  R-180 F6), :105-107 (palette). Evidence: lane DD carried (9ac9c8b); `session_payload.py` :1440 W8 words.
- Print: :117-129 (each slide on its own sheet between two strips, Edge / Chrome; another browser or scripting off ->
  ONE sheet with the marking and a note; the selection is cleared; the title-box selection survives; scripting-off
  partial selection prints one blank sheet; Chromium + Save as PDF only; A6 200 %). Evidence: lane P carried (d02bbcb);
  P-RV1 NOTE-A; DESIGN-P-v3 §2.
- The Desktop shortcut: :158-175 (written once; `--shortcut` / `--no-shortcut`; a newer pyz in the old one's place
  writes nothing). Evidence: `lodestar/shortcut.py` `ensure(force=…)` :266-297; `__main__.py` :126-130, :208.

## 1. The version (lockstep with `web/lodestar_shell.py` VERSION) — CHANGE

- :224 "… nothing is fetched. Version 2.4.0." -> "… nothing is fetched. Version 2.5.0."
  Evidence: `tests/lodestar/test_lodestar_pyz.py::test_the_readme_states_the_version_the_program_reports` (:1246-1252)
  and `tests/lodestar/test_lodestar_surface_uid.py` :671 (see VERSION-PLAN.md).

## 2. What you need — CHANGE (false today for a .mpp; STAGEF-026)

- :139 "**Python 3.10 or newer** — nothing else, and no internet." is FALSE for a `.mpp`. Proposed:
  "**Python 3.10 or newer** — nothing else, and no internet, for an Excel list or an MS Project XML file. To read a
  native **.mpp** LODESTAR also needs **Java 17 or newer** and the **`mpxj`** folder that comes with it, kept beside
  `LODESTAR.pyz`."
  Evidence: `mpp_bridge.MIN_JAVA = 17` (:205); `_KEEP_OURS` "Keep the mpxj folder that came with LODESTAR beside
  LODESTAR.pyz." (:329); the page's own `SCHEDULE_HELP` (lodestar_studio.py :210-211) "A .mpp needs Java 17 or later and
  LODESTAR's converter folder (mpxj); an .xml needs nothing more."

## 3. A schedule — ADD (the README says nothing of `.mpp` / MS Project XML; lanes CONV, RS, R1, R3, R4)

Proposed new section after "## The Excel list" (the page's own words, `SCHEDULE_HELP`, are its source):

> ## A schedule (.mpp or MS Project XML)
>
> Either page also takes a schedule — a native **.mpp** or its **MS Project XML** (.xml). You choose its swimlane field
> from its Text fields and the include flag that marks the tasks to draw from its Flag fields; a task is known by its
> **Unique ID**, so a schedule has no header to set up. The part of a task's bar done through its Stop date is shaded.
>
> **The converter.** LODESTAR converts a .mpp only with the converter it was built with — the `mpxj` folder that comes
> with `LODESTAR.pyz`. Before each conversion it checks the 25 files of that folder that Java loads, byte for byte. A
> converter from an installed POLARIS, or any other copy, is used only if it is exactly the same; otherwise LODESTAR
> refuses the .mpp and says where it looked. The page says which converter read your file.
>
> Its limits: a converter rebuilt with `tools/mpxj/setup.sh` is refused; an `mpxj` folder beside LODESTAR that is
> incomplete or open to other users is reported, not skipped, even when a good one exists elsewhere; Java options set in
> your environment (`JAVA_TOOL_OPTIONS`, `JDK_JAVA_OPTIONS`, `_JAVA_OPTIONS`) are not judged — LODESTAR checks the
> converter's files, not what such an option tells Java to load; it was measured on files saved by MS Project 2010 or
> later (.mpp format 14) only; on Windows the converter folder is protected only by where it is.
>
> **A restored slide's shading.** A slide restored from a PowerPoint, PDF or Excel export shades its bars as the export
> recorded them; LODESTAR cannot tell from a restored file whether work stopped before the Stop date, and the page says
> so. Load the .mpp to have it checked.
>
> **Text encoding.** An MS Project XML file is read as UTF-8 only — MS Project writes UTF-8. A file whose bytes are not
> UTF-8, or that declares another encoding, is refused by name: save it as XML again from MS Project.

Evidence: CONV-DESIGN-v2 §6 (README words as ruled, R-139; limits (a)-(d), (f); (e) is the RS sentence);
`mpp_bridge.py` :26, :328-329; `RESTORED_SHADING` (lodestar_studio.py :444-448); `NOT_UTF8_REFUSED` /
`OTHER_ENCODING_REFUSED` (schedule_read.py :689-697); R-177 Q1 (a declared ISO-8859-1 over all-ASCII bytes is refused
too). **NOT verified by this draft:** whether a schedule's ".mpp as large as N MB" / "64 MB XML" limits (STAGEF-020) and
the bridge's temp-copy sentence (STAGEF-016: "live only in memory" at :216 is reworded to the truth) belong here — they
are the stage-C items of `session15/worklist/STAGE-E-WORKLIST.md` (STAGEF-001, -002, -009, -016, -020, -026, -041,
-045, -055), not drafted.

## 4. The compass icon and `--shortcut` — CHANGE (from the icon patch, with ICON-V's TEXT fixed)

The icon patch (`session20/wip/ICON-build-on-8771201d.patch`) already changes :160 "with its own ✦ icon" -> "with its
own compass icon" and adds a paragraph after :175. ICON-V's TEXT: the paragraph states the icon-cache premise as fact
("a path no desktop has ever seen the star under, so its icon cache has no old picture for it") while `shortcut.py`
marks it UNVERIFIED. Proposed paragraph (replacing the patch's):

> **The compass icon (LODESTAR 2.5).** Up to 2.4 the icon was a gold ✦ star; from 2.5 it is a nautical compass, kept
> under new file names (`LODESTAR-compass.ico` / `.icns` / `.png`), so a desktop that remembers the star's picture should
> not show it for the new file (not yet seen on Windows). A shortcut an older LODESTAR made gets the compass when 2.5
> rewrites it: on its first run from a new folder, or — when 2.5 replaces the old `LODESTAR.pyz` in the same folder,
> which writes nothing (above) — by starting it once with `--shortcut` (`py -3 LODESTAR.pyz --shortcut` on Windows;
> this also starts LODESTAR). If the Desktop still shows the old picture, refresh it (F5). The star's old icon file is
> left where it was.

And :175 "(measured on Linux with LODESTAR 2.2 and 2.4)" -> "(measured on Linux with LODESTAR 2.2, 2.4 and 2.5)".
Evidence: ICON-B / ICON-V premise runs (S1 star; S2 in place writes nothing, mtime unchanged; S3 `--shortcut` compass;
F2 new folder compass; D2 deleted + new folder recreated); ICON-V NOTE (the command also starts LODESTAR; F5 UNVERIFIED).
NOT changed: :153 "take a star fix" — the in-page mark stays unless the operator says otherwise (question 2, default leave).

## 5. Lane R limits — ADD at R3 + R4's carry-in (R3 + R4 are not on the tree yet)

- Compare bullet (after :34 "…if the roles are reversed."): "On a schedule pair, each side's values are headed by its
  own file's name for the field (`Prior Stage (Text2)`, `Current Phase (Text2)`), and the page notes any field the two
  files head differently — LODESTAR pairs a field by MS Project's field number, not by its name. A duration you choose
  to show is headed by the day it is counted in — `Duration (d = 8 h)` — on the page, in the Excel export and on the
  slide." Evidence: `HEADED_DIFFERENTLY`, `_headed` (R34 patch :398-417, :339); R-180 Q3. (If the operator answers
  question 3 "table headings only", drop "and on the slide".)
- After "The slide always fills the page" paragraph (:85-97): "A slide draws dates from 0002-01-01 to 9998-12-31. A list
  or risk row dated outside is skipped by name, a schedule holding such a date is refused, and a data date or a date
  window outside is not applied." Evidence: `OUTSIDE_DRAWN` (R34 patch :100); R-180 Q9 / Q10 / Q10b.
- After "Restore a slide" (:51-67): "A restored file is held to the bounds of a sheet: a record nested deeper than any
  LODESTAR record, rows numbered past Excel's last row (1,048,576), wider than 16,384 cells, or making a sheet of more
  than 20,000,000 cells is refused by name." Evidence: `MAX_JSON_DEPTH = 64`, `TOO_DEEP` (session_payload.py :165,
  :192); xlsx_read.py :64-72; session_payload.py :572-582 (R1 + R2 carried, f135412).

## 6. The root README — CHANGE (not `lodestar/README.md`; R-146)

- `README.md` :486 (troubleshooting row "A `.mpp` fails with *MPXJ runner not found*": "Re-run the installer, or point
  `SF_MPXJ_HOME` at a `tools/mpxj` copy …"): LODESTAR honours `SF_MPXJ_HOME` as a PIN (`mpp_bridge._MPXJ_PINS` :252) and
  REFUSES any folder not byte-identical to its own, so pointed at an installed POLARIS's July converter it refuses every
  .mpp. Proposed addition to the row: "(POLARIS only: LODESTAR uses only the `mpxj` folder it came with — leave
  `SF_MPXJ_HOME` unset for LODESTAR.)" Evidence: R-146; `mpp_bridge.py` :17, :85.
- `docs/USER-GUIDE.md` :367 "**LODESTAR 2.4** (ADR-0555 …)" and STAGEF-087 / -123 (`lodestar/README.md` :54, :105-106 and
  USER-GUIDE :354) — the lead's call whether 2.5.0 gets a paragraph there; not drafted.
