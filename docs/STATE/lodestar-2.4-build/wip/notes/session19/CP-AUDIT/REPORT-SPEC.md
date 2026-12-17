# REPORT-SPEC (verifier slice: report-spec-docx) — CP Comparative Analysis, UID 152

Written here, not at the requested `/tmp/claude-0/s/288750596897/scratchpad/cpv/report-spec-docx/REPORT-SPEC.md`:
plan mode became active during this agent's run. After that point the only file this agent could write was this plan
file. Every check below ran in memory: python `-I` stdin scripts; MPXJ writing to `/dev/stdout`; POLARIS run from
the read-only checkout with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH=<checkout>/src`. Printed
`schedule_forensics.__file__` = `/home/user/Schedule-Manipulation-Analysis-Tool-Experiment/src/schedule_forensics/__init__.py`
(main 16368b22). Nothing in the repo was edited. Times (date -u): 2026-12-17 19:18 to 19:30.

## A. The docx as delivered (read whole with python-docx; zip parts; 6 PNGs)

Package: word/document.xml plus 6 PNG files (matplotlib 3.11.2, 220 dpi). docProps say it was created by python-docx
and then re-saved once by Word (19 pages, 6,720 words). `docMetadata/LabelInfo.xml` holds a sensitivity label with
removed="1". The Word user name in core.xml is a personal detail and is not repeated here.

### A.1 Page and type (measured)
- US Letter portrait 8.5x11. Margins: left/right **0.9 in**, top/bottom **1.0 in** (the audit says "0.9 in margins").
- One section. Header and footer are empty.
- Normal style is Calibri 10.5 pt.
- The title is a **Normal paragraph with direct formatting** (24 pt, bold, #1F3A5F). It does not use the Title style.
- The subtitle is a Normal paragraph, 14 pt, #555555: "Endpoint: Unique ID 152  |  Longstar Master IMS".
- Heading 1 is 14 pt bold #1F3A5F. Heading 2 is 13 pt bold #1F3A5F. Lists use List Bullet.
- Every table uses Table Grid. The header row is filled #1F3A5F with bold white text.
- Table text size by table: 8.5 pt for T0, T1, T2, T5 and T11; 8.0 pt for T3, T4, T8, T9 and T10; 7.5 pt for T6, T7, T12 and T13.
- Fixed column widths per table:
  - T0: 2.2 / 2.2 / 2.2
  - T1: 2.6 / 1.4 / 1.4 / 1.3
  - T12 and T13: .5 / .45 / 1.65 / 1.15 / 1.15 / .7 / .6 / .5
- In Appendix A, the 16 V1-only rows are shaded **#FCE4D6**. Appendix B has no shaded rows (0 joined).
- Page breaks fall after the front matter, after Section 1, and before Appendix A, B and C.
- Figures are inline PNGs in centred paragraphs. **There are no caption paragraphs and no "Table N" labels.** Figure
  numbers exist only inside the images. The tables are unnumbered: T0–T13 are the audit's labels.
- Paragraph pattern: a bold lead-in run followed by a plain run ("**Finish movement.** The forecast finish…").
  Bullets use a bold lead ("**+216 days:** UID 7260…"). Notes are italic paragraphs.

### A.2 Body order (P = paragraph index, T = table)
- **Title, subtitle, T0** (8x3: Item | Version 1 (earlier) | Version 2 (later)).
  - Rows: Source file; Project title (file property); Status date; Revision number (file property); Last saved (file property); Tasks (incl. summaries) / links; Project finish (stored).
  - Then the report line: "Report date: December 15, 2026. All dates are as recorded in the schedule files (schedule local time). Durations are in working days of 8 hours (480 minutes per day, per the files' project settings)."
  - Page break.
- **H1 "1. Executive Summary"**, in this order:
  - Finish movement: "The forecast finish of UID 152 moved from Oct 02, 2026 12:00 in Version 1 to Apr 19, 2029 10:06 in Version 2: a slip of 930 calendar days (659 working days on the Dynetics Standard calendar) between two status updates taken 31 days apart."
  - Path volatility: "…76 tasks and Version 2's has 60, matching the SSI Tools directional path exports task for task. 60 tasks are on both paths, 16 left the path and 0 joined it. Critical Path Volatility (membership) is 21.1%, and 91.7% of Version 2's path tasks are either new to the path or carry a changed duration, % complete or predecessor set."
  - Bullet "Path narrowed: …The path narrowed; it did not move to new work."
  - Biggest drivers: "The slip is not explained by normal progress. … Six tasks account for 902 of the 930 calendar days:"
  - 7 bullets in **reverse attribution order**: +216 (7260), +18 (5376), +360 (4136), +76 (6956), +209 (5539), +23 (6997), +28 residual.
  - Italic note: "These attributions are sequential: … Section 5 has the method."
  - Schedule integrity observations: "…They are stated as observations with evidence, not as conclusions about intent:", then 6 bullets: Future actuals; Blanket duration changes; Progress reversed; Constraints removed; Incomplete work in the past; Stored critical flags.
  - **Figure 1** (image1, 6.6x2.88).
  - H2 "Key metrics", then **T1** (11x4). Page break.
- **H1 "2. Sources, Version Order and Method"**, in this order:
  - Version order (status date, revision 9→14, last-saved contradiction, "should be confirmed against the configuration record").
  - Data extracted (the field list; "day by day from 2016 through 2031").
  - Independent recalculation (7 bullets).
  - Validation ("1,723 of 1,723 … 1,722 of 1,722").
  - Definitions (4 bold-lead bullets).
  - Limitations.
- **H1 "3. Endpoint UID 152"**, then **T2** (10x3).
  - Rows: ID / WBS; Name; Type; Forecast finish (stored and recalculated); Baseline finish; Variance to baseline (calendar days); Stored total slack / critical flag; **Only predecessor**; Constraint / deadline.
  - Then: "UID 152 exists, is active and is not a summary in both versions, so the analysis proceeded. Its definition and its single predecessor are unchanged; all of the movement comes from upstream."
- **H1 "4. Critical Path Volatility and Changes"**, in this order:
  - **Figure 4** (image2, 5.2x2.08).
  - "Where the path changed" paragraph ("…so the narrowing is caused by duration and date changes, not by re-wiring.").
  - **Figure 3** (image3, 6.8x1.88), then **Figure 2** (image4, 6.8x4.82).
  - "Figure 2 shows both paths on the same time scale…"
  - H2 "Tasks that left and joined the path" and **T3** (17x7), then a note sentence.
  - H2 "Changes on tasks that stayed on the path", **Figure 6** (image5, 5.6x5.23), **T4** (61x8, day-only dates), then the summary sentence "55 of the 60 shared path tasks have a different duration…".
- **H1 "5. What Moved UID 152: Driver Attribution"**:
  - Method paragraph, then **T5** (9x4: Step | Finish change | UID 152 finish | Path then starts at). Rows run in attribution order: V2 as recorded, 6 restores, V1 as recorded.
  - Residual paragraph ("…the other 902 days are not.").
  - "**Why this matters.**" paragraph.
  - Italic sensitivity note.
- **H1 "6. Near-Critical Paths and Float Erosion"**:
  - **Figure 5** (image6, 5.8x2.63), then the paragraph "Version 1 has 38 … Version 2 has 45. … went from 13 to 11. The path is less stable in Version 2…".
  - H2 for V1 and **T6** (39x8); H2 for V2 and **T7** (46x8).
  - H2 "Largest float erosion (tasks feeding UID 152 in both versions)" and **T8** (16x5), then a note.
- **H1 "7. Logic, Constraint and Data-Integrity Observations"**:
  - Intro: "These are observations from the file data. Each would normally be raised with the schedule owner for explanation; none of them is by itself proof of intent."
  - **T9** (14x4). Columns are **Version 2 before Version 1**: Observation | Version 2 | Version 1 | Effect on UID 152.
  - 13 rows, in the order the audit lists.
- **H1 "8. Validation: Recalculation and SSI Tools Match"**:
  - Background ("An earlier draft … 98.4% … 93.1% …").
  - H2 "Root causes of the earlier date differences" and **T10** (10x3: 8 causes + Total 27/119), then a paragraph.
  - H2 "Automated tests" (34 passed, 4 bullets).
  - H2 "Match against SSI Tools directional path exports" and **T11** (6x3), then a closing paragraph.
- **Appendix A** (page break; intro; **T12** 77x8, dates "Nov 01, 2024 08:00").
- **Appendix B** (page break; **T13** 61x8).
- **Appendix C** (page break; workbook contents paragraph).

### A.3 Figures (measured inside the PNGs)
- **The figure numbers in document order are 1, 4, 3, 2, 6, 5.** Each title band was rendered to ASCII: image1
  "Figure 1. Moveme…", image2 "Figure 4. Path…", image3 "Figure 3. Path…", image4 "Figure 2. Driving…",
  image5 "Figure 6. Durati…", image6 "Figure 5. Float…".
- The text references agree with those numbers ("Figure 2 shows both paths", "Wider bands are shown in Figure 5").
- Palette, from pixel counts: orange #F37430, blue #2A7DE1, grey #9B9B9B, dark grey #666666.
  - image2 has no blue, because joined = 0 and so the Joined segment has zero width.
  - image1 is mostly dark-grey (the total bar) and orange, with a small blue residual.
- Figure 5 bar labels, read from the image:
  - V1 = **[76, 29, 9, 13, 33, 293]** (sum 453)
  - V2 = **[60, 25, 20, 11, 17, 302]** (sum 435)
- Not verified (no OCR, and in-memory ASCII of whole titles costs too much): the full title wording, axis titles and the
  Figure 1 bar order. They are consistent with the colours and sizes. Mark them UNVERIFIED.

## B. Where audit §6 differs from the docx
| Audit §6 says | Docx actually | Verdict |
|---|---|---|
| 0.9 in margins | L/R 0.9, T/B 1.0 | PARTIAL |
| Title 24 pt bold #1F3A5F | Normal + direct format (not the Title style) | CONFIRMED (style detail added) |
| Headings H1/H2, Table Grid, header #1F3A5F white | yes; H1 14 pt, H2 13 pt; table fonts 7.5-8.5 pt; fixed widths; row shade #FCE4D6 | CONFIRMED, incomplete |
| No header or footer text | empty | CONFIRMED. POLARIS must NOT copy this: Law 1 requires CUI header + footer |
| Prose dates "Oct 2, 2026" | Exec Summary P6 prints "Oct 02, 2026 12:00"; others "Mar 27, 2025", "Sep 1 to Sep 28, 2027" | PARTIAL: the docx is inconsistent |
| Table 0..13 numbering | no table captions in the docx | the audit's labels are not in the docx |
| Fig order 1,4,3,2,6,5 | confirmed by image read | CONFIRMED; the operator chose renumber |
| Table 1: last two rows only with SSI, else "not checked" | the recalculation row does not depend on SSI | PARTIAL: only the SSI row is conditional |
| Table 1 Change column | docx prints "+-16" (path length) and "7" (unsigned near-critical) | NEW: a formatting bug the spec should not copy. Use a signed format ("−16", "+7") |
| "783 tasks feeding UID 152 (all logic ancestors)" | ancestors = **782**; 783 includes UID 152 itself | NEW: off-by-one wording, repeated by the audit (F3). Spec: "783 tasks in the trace (782 ancestors + the endpoint)" |
| Float distribution "incomplete tasks that feed" | sum 453/435 = 452/434 incomplete ancestors **+ the endpoint** in bin 0; path counts 76/60 also include the endpoint (SSI convention) | NEW: the spec must define it |
| Table 2 row "Only predecessor(s) (UID, type, lag)" | "Only predecessor" / "UID 7451 (FS, 0d)" | CONFIRMED |
| Exec drivers bullets | reverse attribution order; T5 forward | CONFIRMED |
| T8 "15 most negative" | yes; ties ordered by UID ascending | CONFIRMED + tie rule added |

## C. Numbers: docx vs POLARIS (repo files, main 16368b22) vs independent oracles
Oracles:
- **(O1)** MSPDI XML from the vendored MPXJ, read with ElementTree. This is independent of POLARIS's importer and engine (MPXJ is shared).
- **(O2)** The SSI export `00_REFERENCE_INTAKE/Large_Test_File_UID_152_Directional_Path_Analysis_2026-7-8-8-45-50.xlsx`: 76 rows, Project 'Large_Test_File', all Path 01 at 0 days.
- **(O3)** The docx itself: Duet's separate engine, independent of POLARIS code.

| Quantity | Docx | POLARIS HEAD | POLARIS strict (slack <= 0) | Oracle | Verdict |
|---|---|---|---|---|---|
| tasks / links V1, V2 | 2,126/2,702; 2,125/2,698 | same | | O1: 2,125+UID0 / 2,702; 2,124+UID0 / 2,698 | CONFIRMED |
| status, title, project finish | Feb 07 2025 17:00 / Mar 10 2025 17:00; Longstar Master IMS; Sep 29 2028 08:00 / Apr 20 2029 09:39 | same | | O1 same | CONFIRMED |
| Revision / last saved | 9 / 14; Dec 11 2026 / Aug 06 2026 | n/a (not modelled) | | O1: Revision 1 / 1; LastSaved 2026-07-15 15:10 / 15:12 | **repo files differ in file properties.** The operator's files are re-saves (hash claim plausible, UNVERIFIED: the files are not available) |
| UID 152 finish | Oct 02 2026 12:00 / Apr 19 2029 10:06 | stored the same; CPM axis also the same | | O1 same | CONFIRMED |
| slip | +930 cd; 31 d between status dates; baseline variance 246 / 1176 | | | date arithmetic | CONFIRMED (659 wd not checked) |
| UID 152 stored TS | 513.5 d / 0 d | | | O1 TotalSlack 2464800 (tenths of a minute) = 513.5 d; V2 Critical=1 | CONFIRMED |
| constraints V1 to V2 | 84 SNET, 1 MSO, 1 FNET to none | | | O1 type 4:84, 2:1, 6:1 to all 0 | CONFIRMED |
| path size | 76 / 60 | 76 / **63** (+906 at 100 min, 7406 at 379, 7447 at 325) | 76 / 60 | O2: V1 76/76 slack AND start/finish equal. **No V2 SSI export in repo or upload package** | V1 CONFIRMED; V2 = POLARIS-strict agrees with O3 only; SSI V2 UNVERIFIED |
| shared / left / joined; volatility | 60/16/0; 21.1% | 62/14/1 (7447); **19.5%** | 60/16/0; 21.1% | O3 | CONFIRMED (needs F1) |
| path change ratio | 91.7% | | 55/60: 55 dur changed, 1 % changed, 0 pred-set changed | O3 | CONFIRMED |
| trace size | "783 feeders" | 783 incl. focus | | O1: 782 ancestors | CONFIRMED number, wording off by one |
| near-critical (0,10] / (10,20] | 38/45; 13/11 | same; **set-equal to T6/T7 (38/38, 45/45)** | | O3 | CONFIRMED |
| RF values T6/T7/T3/T8 | | equal to 0.006 wd on every row **except V1 UID 5539: docx 1.00, POLARIS 9.00** | | O3 | CONFIRMED except 5539 |
| float bins | V1 [76,29,9,13,33,293], V2 [60,25,20,11,17,302] | V1 [76,28,10,13,32,294], V2 exact | | O3 (image read) | V2 CONFIRMED; V1 differs by 5539 (0-5 vs 5-10) + one task across 20-60 / >60; which engine is right is **UNVERIFIED** |
| erosion top 15 | as T8 | same UIDs and values | | O3 | CONFIRMED |
| Appendix A/B | 76/60 rows | path set equal; stored start/finish equal to the minute 76/76, 60/60 | | O1 dates via importer | CONFIRMED |
| project finish print (CPM-001) | | V1 CPM axis prints 2028-09-28 17:00 vs stored 09-29 08:00 | | O1 | CONFIRMED |

The six 783-row SSI "UID_152 … ALL / All Dependents / Leveled / Resource_Level / (OverAl Fixed)" exports are **not**
of V1 or V2: their slack is exact on only 52/783 rows and start/finish on 333/783 against either file. Their Project
names (Large Test File, Large Test File Leveled, Leveled (OVERALLOCATION FIXED), …) point to the earlier
leveled/unleveled states. **They cannot settle the V1 bin dispute.** Golden `ssi_uid152` is the 76-row V1 path
(Large_Test_File.mpp, 'USA OTB Master IMS', the same content as 'Large Test File.mpp': 2,126/2,702, same status, finish
and path). Golden `ssi_uid152_leveled` is the Leveled file.

**Can the repo files stand in?** Yes for every schedule-content number in the report (counts, dates, path, RF, bins,
near-critical, volatility). No for T0's Revision and Last-saved rows and the Version-order paragraph's
last-saved contradiction. No V2 SSI export exists, so the "matches SSI" rows for V2 cannot be produced from the repo.

## D. Build map (what each section reuses / what is missing)
| Section | Reuse | Missing |
|---|---|---|
| T0 front matter | `Schedule.project_title/status_date/project_finish/source_file`, counts | **revision, last-saved not in the model** (importer must read MSPDI `Revision`/`LastSaved`, XER equivalents) |
| Exec / Key metrics / §4 path sets | `engine/driving_slack.compute_driving_slack(s, uid)` (after F1 strict membership); `driving_path.topo_order` | an engine module (e.g. `engine/cp_comparative.py`) for endpoint-path Jaccard volatility, change ratio, left/joined, tied-branch/side-link description, link diff (`engine/diff.diff_versions` gives links) |
| Volatility | `web/components._volatility_data` = Jaccard on `effective_critical_set` (project-wide, stored-flag-first). Not endpoint-relative | endpoint driving-path volatility (audit F3's "nothing computes volatility" is PARTIAL: project-wide Jaccard exists in the web layer) |
| §3 endpoint | Task fields; `stored_total_float_minutes`, `stored_is_critical`, baseline, constraint | refusal guard (missing / summary / inactive / no predecessors) as a named refusal |
| §5 attribution | `engine/change_effects` (revert ONE structural change alone), `engine/path_counterfactual` (revert left-path tasks) | **the sequential restore-first-path-task loop over progress fields (pct, actuals, Resume)**. Must run on `compute_cpm`, because `driving_slack.date_basis` reads STORED dates, which do not move when fields are restored. Trust depends on CPM-002/CPM-029 (split/leveling). POLARIS CPM reproduces UID 152 finish on both files today, but the restored intermediate states are not proven |
| §6 near-critical, bins, erosion | driving_slack RF (minutes / 480) | bin function (right-closed 0, 0-5, 5-10, 10-20, 20-60, >60; endpoint in bin 0); erosion sort (most negative, tie by UID) |
| §7 observations | `engine/manipulation.detect_manipulation` (deleted tasks/logic, shortened durations, constraint tightening, calendar loosening, baseline/actual date changes, added logic), `engine/diff` | future actuals after status date; Resume moved beyond status date; duration inflation + % reversal; bulk/fractional-hour durations; % complete decreased; actual starts moved earlier; not-started before status date; open ends; Effect-on-endpoint grading (High/Medium/Low/Info). Several may exist in `metrics/` (DCMA invalid dates): check before building |
| §8 validation | `CPMResult` disclosures (`split_driven`, `leveling_driven`, …), stored-date reproduction count | the root-cause table must be POLARIS's own causes, not Duet's; SSI path import (std-lib `reports/xlsx_read.read_xlsx`; the `.txt` form the audit used is unspecified) |
| Appendices | driving_slack + Task fields | row shading |
| DOCX writer | `reports/docx.render_document`: std-lib, byte-deterministic, **CUI header+footer on every page**, vector DrawingML charts (`Chart` rects/dots/polylines/labels; ADR-0124), `Heading/Paragraph(lead, italic)/DocTable` | header-row fill + white text, per-row fill, column widths, per-table font size, bullets, page breaks, margins (fixed 0.75 in = 1080 tw), H1/H2 colours. **Additive only**: the SRA report, Brief and Briefing share `render_document`, and their bytes must not move |
| XLSX workbook | `reports/xlsx.render_xlsx(TableSet)`: one Table per sheet, CUI odd header/footer | nothing structural. The 12 sheets map to Tables |
| Figures | DrawingML vector charts in docx; vendored JS / server SVG on the web page | the 6 chart builders (waterfall, stacked bar, alignment dots, twin Gantt, dumbbell, grouped bars). **No matplotlib, no PNG** |
| Web page | per-page module pattern (`web/<family>.py`, ADR-0390), `/export/{fmt}/…` routes, `SessionState.ordered()` | new page + downloads (operator chose). It must follow DESIGN-SYSTEM chart contract and the 4 themes |

## E. Constraints a POLARIS build must honour
1. Runtime std-lib I/O only (Law 1; the net-egress guard checks `dependencies`). No python-docx, openpyxl or matplotlib
   in `src/`. Tests may use them (they are already used as test oracles).
2. CUI marking on every page of the docx and every sheet of the xlsx (existing header/footer parts).
   - Note: the docx and xlsx writers stamp a **fixed** "CONTROLLED UNCLASSIFIED INFORMATION (CUI)".
   - The pdf and pptx writers take the session marking (ADR-0426).
   - ADR-0565 and ADR-0568 govern **browser-printed pages** (the new web page inherits them through `_page`/`_LAYOUT`).
     They do not govern docx. The audit's "ADR-0568 prints the marking on every page" for the docx is therefore PARTIAL.
3. Air-gap: no remote assets; vendored JS only; strict CSP.
4. Numbers come from the engine and are cited (file + UID + task name). Prose is deterministic templates. The AI
   layer, if used, goes only through `ai.citations.reattach`, and loaded terms are refused. The docx's "not as
   conclusions about intent" stance matches ADR-0132.
5. Law 2: F1 (strict membership) must land first, or the report prints 63 / 19.5%. Before §5 can be trusted, the
   CPM-002 started subset and CPM-029 must be fixed, or the report must print a named warning.
6. Byte-determinism of `render_document` (existing tests). New features are additive.
7. CUI-guard: no `.docx` or `.xlsx` fixture outside `tests/fixtures/`. The reference docx must not be committed as
   a test oracle except under the intake channel.

## F. Questions only the operator can answer
1. Inputs: is the report produced from exactly two loaded versions plus a typed endpoint UID? (Order them by
   status date. What happens when 3 or more are loaded?) Should optional SSI directional-path exports be accepted per
   version as .xlsx (the repo format)? The audit used `.txt`: which format does SSI emit for the operator?
2. A **V2 SSI directional-path export for UID 152** (and, ideally, SSI "all dependencies" exports for V1 and V2).
   Without it, V2's "matches SSI" row prints "not checked", and the V1 bin dispute (UID 5539: 1.00 vs 9.00 wd)
   stays open.
3. Figure numbering: answered (renumber in reading order).
4. Endpoint counting convention: print "783 tasks feeding" as the docx does, or "782 ancestors (+ endpoint)"?
   Should the path count include the endpoint (the SSI convention does)?
5. The docx has no header or footer. The POLARIS export will carry CUI banners. Should a session marked
   UNCLASSIFIED change the docx/xlsx banner text, as pdf/pptx already do? That is a Law-1 decision.
6. Driver attribution (§5): does the operator want it in v1 of the report, given that it needs a recalculation that
   reproduces MS Project after field restores? Or should it be deferred behind a named warning?
7. Wording: copy the docx's sentences verbatim as templates, or "much the same way" with POLARIS's own terms
   (Driving Slack, tiers)?
8. Revision number / last saved: add them to the model (an importer change) to print T0 and the version-order
   cross-check?
