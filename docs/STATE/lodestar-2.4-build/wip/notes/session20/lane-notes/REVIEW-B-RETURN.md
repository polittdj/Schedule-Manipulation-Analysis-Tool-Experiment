# REVIEW-B — independent LAW 1 / LAW 2 spot-check of the shipped LODESTAR 2.5.0 archive (PR #738)

Reviewer: REVIEW-B (Fable). Date: 2026-12-18. I built none of this.

**Verdict: APPROVE-WITH-NOTES.** No LAW 1 breach, no wrong number on a tracked file, no false README
sentence about a limit. One README limit is narrower than the behaviour (note N1) and one silent
omission was found on a non-MS-Project file (note N2); both are the lead's to rule.

## What was reviewed, and how

- Tree: `/home/user/b738` at HEAD `309041e` plus its STAGED close-out (31 files; of the shipped
  program only `lodestar/README.md` is staged; no unstaged change). `origin/main` (`16368b2`) is an
  ancestor of HEAD. Read-only there; `git fetch origin main` only.
- My copy: `/tmp/claude-0/s/633146967856/scratchpad/build/review/REVIEW-B` (3,891 files = `git ls-files`).
  `lodestar/LODESTAR.pyz` sha256 `4f34c4f2…c55cf1b`, identical to b738's; `tools/lodestar/build_lodestar.py --check`
  in my copy says it is current with `src/`.
- **The export command in my brief is broken** (N8): `git ls-files -z | xargs -0 tar -cf -` makes several
  tar archives in a row and the reading `tar` stops at the first one's end mark — I got 9 top-level
  entries and no `lodestar/`. I used `git ls-files -z | tar --null -T - -cf -`.
- The archive was run as a program: `python3 -I LODESTAR.pyz --no-browser --no-shortcut --port 8765`
  (CPython 3.13.18) from a scratch folder holding only `lodestar/*` and a copy of `tools/mpxj` as `mpxj/`,
  `env -i` with a fresh HOME and TMPDIR; and once more with
  `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10 -I` under `strace -f -e connect,bind`.
- Browser: Playwright's headless Chromium 158; every request of every context was recorded.
- All scripts are mine (`…/review/REVIEW-B-run/scripts/`): `drv.py`, `run_page.py`, `prints_edge.py`,
  `sheets.py` (reads every PDF sheet with `pdftotext -bbox-layout`), `exports_mark.py`, `ownread.py`
  (ElementTree only), `law2*.py`, `known.py`, `mk_hostile.py`, `hostile.py`. Nothing was imported from
  the product or its tests. Evidence is under `…/review/REVIEW-B-run/out/`.
- Red before green: `sheets.check` fails a CUI PDF asked for as Unclassified; `exports_mark` fails a
  pptx/xlsx of the other marking; `law2_full` on a state copy with one finish and the data date changed
  reported exactly those two (`out/MUT`).

## The samples (my own choice)

No tracked `.xml` carries a Flag1–Flag20 field (24 read with my reader), so
no tracked XML can be drawn: the page says so ("This schedule has no Flag1 to Flag20 field…"). (All 32 tracked MSPDI files were also searched for a Flag1–Flag20 FieldID: none.) So:

| Name | File | Mapping | Drawn |
| --- | --- | --- | --- |
| MPP | tracked `00_REFERENCE_INTAKE/mpp/Large Test File2.mpp` | swimlane EV Steps (Text26), include Plng Pkg (Flag2) | 22 of 47 flagged (25 have no swimlane value, named), 1 slide |
| XML A | MS Project XML the vendored converter makes from tracked `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` (22.9 MB) | Text26, Handoff (Flag9) | 112 of 186, a deck of 2 slides |
| XML B | tracked `00_REFERENCE_INTAKE/references/TP1_Library_Progressed.xml` with ONLY a Flag1/Text1 definition and values inserted by me (text insertion; task bytes otherwise untouched) | Phase (Text1), Show (Flag1) | 25 of 26, 1 slide |
| as tracked | `tests/fixtures/golden/project2_5/Project5.mspdi.xml`, unchanged | Text1, no flag exists | nothing drawn (by design) |
| Compare | PRIOR = XML A, CURRENT = MPP | Text26 + Flag2 (22 items, 1 slide) and Text26 + Flag9 (112 items, 2 slides) | |

## (1) LAW 1

**Printed sheets** — every sheet read; "marked" = the top-most and the bottom-most text line of the
sheet are the session's marking, at least two marking lines, and the other marking nowhere on it.

- Timeline (MPP, XML A deck, XML B) and Compare (1 slide, and the 2-slide deck), each in CUI and in
  Unclassified, each by the page's **Print** button (`window.print` was called once; the deck built
  2 `.ls-print-page` sheets) and by a browser print (`Page.printToPDF`, which fired `beforeprint`),
  plus A4-portrait-60 % and Letter-landscape-150 % variants: **every sheet of every PDF marked top and
  bottom, 0 failures** (78 print PDFs in all). Background graphics off: the strips still print (viewed as
  images). (`out/TP1_timeline.log` holds 4 stale "all-marked=False" lines: my checker did not yet know the
  words "Unclassified • no CUI controls asserted"; the same 4 PDFs re-read after the fix are all marked.)
- **Before the slides arrive** (the `/api/state` answer held, then failed, then lost outright), deck on
  Timeline in CUI and on Compare in Unclassified: ONE sheet, marking – the not-loaded sentence – marking,
  no task name on it. The Print button waited and called `window.print` 0 times while the ask was
  held; after the ask failed it printed that one sheet; once answers returned, Print gave both sheets.
- **Scripting off**: ONE sheet, marking – "This browser cannot mark every printed sheet. Print this
  page from Microsoft Edge or Google Chrome." – marking; no task name; also on A5 at 130 %.
- **Nothing drawn** (Project5.mspdi.xml as tracked): ONE marked sheet, "Nothing on this page prints…";
  no Print button; pptx and pdf export answer HTTP 422 with fixed words; the xlsx export is an empty
  list with the marking in every sheet's header and footer.

**Exports** — pptx / pdf / xlsx for all of the above in both markings (36 files read; 6 more byte-identical): every PDF sheet
marked top and bottom; every pptx slide's top-most and bottom-most text shape is the marking and the
other marking is absent; every xlsx sheet (7 on Timeline, 13 on Compare) has the marking as header
and footer. 0 failures. A restored pptx whose record's marking I changed to "public release" came back
as **CUI** ("Marking CUI applied to both pages").

**Nothing leaves.** Browser: over 1,000 requests over all runs (944 in the matrix runs alone), every one to `http://127.0.0.1:<port>`;
0 to any other host. Server under strace (3.10 run, Java child included): one `bind` to 127.0.0.1,
no `connect` to any inet address (only 4 failed AF_UNIX nscd lookups). During the hostile phase on
3.13 (XXE with an `http://…example.invalid` entity included): no `connect` at all.
**Server stderr: 0 bytes in both runs.** Stdout holds the banner, the converter line, "Read with
the .mpp converter at …" per conversion and "LODESTAR stopped." — I searched both streams for 7,818
task names and field values of my three schedules: 0 hits; no file name either. TMPDIR was empty
after every conversion and after Quit; HOME got no file.

**Python 3.10**: same matrix on MPP (Timeline) and Compare — all marked; the 12 exports are
**byte-identical** to the 3.13 run's.

Limits of this evidence (UNVERIFIED by me): only headless Chromium 158 and `printToPDF`. The real
print dialog (Margins None / Minimum), a printer's own margins, Edge, Firefox and Safari were not
tried; my `margin=0` variants did not move the strips (top line at y = 31 pt either way — the page's
own `@page` rule governed), so they prove nothing about the dialog's Margins setting.

## (2) LAW 2

My reader: ElementTree on the MSPDI (for the `.mpp`, on the XML I made with the vendored converter
outside the product). Compared per drawn task, in both markings, against (a) the slide the page
paints (`/api/state` layout, every slide of a deck), (b) the slide's record in the pptx
(`customXml/item1.xml`), (c) the Excel export (items sheet, "Schedule (restore)", change log).

- **Start, finish, percent complete, milestone shape, check mark, name, swimlane, the label's dates
  (m/d/yy), the set of drawn Unique IDs and the left-out list: 0 disagreements** on MPP (22), XML A
  (112), XML B (25), and on 3.10. Each drawn name is printed exactly once in the Print PDFs.
- **Done part**: for every in-progress non-summary task with a Stop date the slide and the Excel
  "Done part" equal (Stop date − Start date) / (Finish date − Start date) in whole days (e.g. UID 4078:
  147/284 = 0.517606), 1.0 at 100 %, none for a summary. The only differences from my formula are my
  oracle's: zero-length 100 % items (UIDs 5345, 5464, 5472; TP1 UID 11) have no bar to shade and carry
  the check mark. Two tasks of XML A (UIDs 3948, 5452) are drawn unshaded and the page names them
  ("work stopped before the Stop date") — an omission said out loud, not a number.
- **Data date** = the file's StatusDate in state, layout, record and the printed subtitle: MPP
  2025-03-10, XML A 2025-02-07, XML B 2026-03-31; on Compare the CURRENT's (2025-03-10), and the
  record holds no PRIOR status date, as the README says.
- **Compare**: prior and current dates, start/finish deltas in calendar days, status counts (17/2/3
  and 67/3/42), "at 100 %" counts and the worst slip (+945 cal d: UID 5596, 2025-12-08 → 2028-07-10)
  all equal my own count; the change log's "finish +N cal d (a to b)" strings match. The only
  differences are form: a one-date item has no separate start delta and its log line says "moved".
- **Geometry**: every bar's left edge and the red line sit at their dates; a bar shorter than 3 slide
  units is drawn 3 wide (its right edge is then past its finish date; the label carries the dates).

## (3) The two disclosed known issues

- **Typed date** — example list, box showing 12/18/2026, typed `03142025` one key at a time
  (120 ms and 600 ms apart): the data date ended at **2026-05-18**, exactly as the README says; the
  session log shows five data dates set on the way (03-18, 01-18, 04-18, 02-18, 05-18). At 5 ms per
  key it ended at 2026-02-18 — a different wrong date, same limit. The slider set first + 40 days
  exactly. README sentence true. "LODESTAR 2.4 does the same": UNVERIFIED (no 2.4 archive run).
- **Year 0026** — text cells in an Excel list: `3/28/0026` → read as 2026, no notice; `0026-03-28`
  and `Mar 28 0026` → year 26, labelled `3/28/26`, takeaway "26 to 2028", no notice. Exactly as the
  README says. Beyond its examples: `28 Mar 0026` → year 26; `3/28/0002` → 2002; `3/28/0099` → 2099;
  `0001-03-28` → skipped by name; `3-28-0026` → unreadable, skipped by name. See N1 for 0100–0999.
- Also true as written: "1 swimlanes"; a 400-digit risk impact answers "LODESTAR hit an unexpected
  error." (it is an **HTTP 500**; what was loaded stays); a 16,000-character risk name took 6.5 s
  (under strace; README: about 5 s).

## (4) Hostile inputs of my own (upload door and restore door, Timeline and Compare)

Five families, 15 files, 41 refused submissions through the page's own drop forms. **No HTTP 500;
every answer HTTP 200 with fixed words; `/api/state` of both pages identical before and after each
one** (all keys but the banner); no injected node, no dialog, no outside request. (A 16th file, the
record with only its marking changed, is a valid record and restored — as CUI; see (1).)

1. XML with a DOCTYPE: an XXE (`file:///etc/hostname` + an http entity) and a 10-level entity bomb →
   "The file carries a document type or entity declaration… it was not read."
2. Fake `.mpp` (OLE2 magic + noise), a real `.mpp` cut to 150 KB, an empty `.mpp` → "…begins as an
   Office compound file… but its directory cannot be read…" / "…is none of them." (Java never ran.)
   The same fake under the name `zz"><img src=x onerror=alert(7)>.mpp`: the name comes back as text
   (`zz%22><img…` in the JSON), 0 `img[src=x]` nodes in the DOM.
3. Poison MSPDI (NaN finish, 30 February, `1e309` percent, negative and 26-digit Unique IDs, script
   tags in names, a hostile file name) → "The schedule carries no usable project start date."
4. Tampered records in a real pptx export: row number 10^400 → "…rows are numbered outside a sheet's
   rows."; 20,000 levels deep → "…nested deeper than any LODESTAR record."; lists of the wrong type →
   "…format 4 but none of its lists was derived from a schedule."; format 99 → "…this program reads
   formats 1, 2 and 4."
5. Tampered xlsx/pdf: a sheet inflating to 300 MB (1.5 MB on the wire) → refused in 5.6 s ("rows out
   of order…"); a row numbered 99,999,999,999 → "…past Excel's last row (1,048,576)"; a pdf cut at
   60 % and a `%PDF` header on noise → "That file carries no slide record…".

(My first hostile run pressed Undo after an accepted restore and walked the session back itself;
that was my harness. The table above is the rerun with a fresh before/after per submission.)

## Blocking

None.

## Notes

- **N1 — README "Limits of 2.5", year bullet is narrower than the behaviour (lead ruling asked).**
  `lodestar/README.md:359-363` says "A year typed 0002 to 0099 in a list is misread or mislabelled."
  Measured (`scripts/known.py` and the y226 / y1926 lists): a year **0100–0999** is mislabelled the
  same way and silently — `0226-03-28`, `3/28/0226` and `Mar 28 0226` are all read as year 226 and
  labelled `3/28/26`; `0100-03-28` is labelled `3/28/00`; the takeaway reads "226 to 2028". (And the
  slash form is read as 20yy only for 0002–0099; `3/28/0226` is NOT read as 2026.) A label shows two
  digits for any year (1926 → `3/28/26`). No sentence there is false, so by the brief this is a note;
  it does understate the range. A one-clause fix would do: "A year before 1000 … (0026, 0226)".
- **N2 — an in-progress task with no Stop date is drawn unshaded and the page says nothing.** XML B's
  three in-progress tasks (UIDs 14, 21, 22 at 60 %, 40 %, 30 %; the file's generator writes no
  `<Stop>`) are drawn with no done part and no notice, under a legend that reads "Shaded: work done
  through the Stop date"; the Excel "Schedule (restore)" sheet says 60 / 40 / 30 with an empty Done
  part. Every started task drawn from the two converter-made files carried a Stop, so
  no tracked file as tracked shows it — it needs an MSPDI from another writer. Suggest a notice like
  the "Bars drawn without shading" one, in 2.6.
- **N3 — the README-disclosed 400-digit risk impact is an HTTP 500** (`README.md:377`). Disclosed and
  harmless to the session; the only 500 I saw.
- **N4 — a chosen data date outlives the schedule it was set on.** After a (mis)typed date, a newly
  loaded schedule draws that date, not its own status date, until **File's status date** is pressed.
  The page says so each time ("the data date is 2026-05-18 (set with the Data date control)") and the
  README says the setting is one for both pages; with the typed-date limit it is worth one more clause.
- **N5 — print evidence is headless-only** (see the limits under (1)). The README already says
  "Measured in Chromium only, with Save as PDF".
- **N6 — "LODESTAR 2.4 does the same"** (twice in the Limits) was not checked by me.
- **N7 — no tracked `.xml` can be drawn** (none has a Flag field), so the MS-Project-XML door is
  exercised here only through converter output and my flag-injected TP1. The operator's own mapping
  (Text4 / Flag13, from the repo's memory note of 2026-12-10) cannot be tried on the tracked copies:
  neither field holds a value in them.
- **N8 — the review brief's export command truncates the tree** (see top). Any reviewer who ran it
  verbatim worked on about a seventh of the files.
- **N9 — small.** A task whose start equals its finish but which the file does not mark as a milestone
  is drawn as a 3-unit bar (as the README's rule says: diamond only where the file says milestone).
  With nothing drawn, the Excel export still downloads (marked, empty) while pptx/pdf answer 422.

## From memory (read-only)

Two notes of the repository's memory bore on this task: the 2026-12-10 note that `page.pdf()` and the
headless shell do not show the Margins-None print defect measured on POLARIS (used to scope N5), and
the note on the operator's Text4 / Flag13 mapping (N7). Nothing in memory asked for any action.

## Files

- Review copy: `/tmp/claude-0/s/633146967856/scratchpad/build/review/REVIEW-B`
- Run folder (program, inputs, scripts, outputs, logs, strace):
  `/tmp/claude-0/s/633146967856/scratchpad/build/review/REVIEW-B-run`
  — logs `out/*_timeline.log`, `out/*_compare.log`; PDFs/exports `out/{TP1,XMLA,MPP,CMP,CMPDECK,MPP310,CMP310}/`;
  traces `out/strace313.txt`, `out/strace310.txt`; server streams `out/server31{3,0}.std{out,err}`.
