# DESIGN-OPTIONS — split tasks ("work stoppage") in LODESTAR — designer, READ-ONLY
Tree: /tmp/claude-0/s/563901153162/scratchpad/wt-738 @ 403324c (branch claude/nice-fermi-vwsjau). 2026-12-10.
Status: COMPLETE.
Inputs read WHOLE: R-74..R-79 (notes/LEAD-RULINGS-A181.md), out/splitprobe.txt, out/PROBE.md (all six steps DONE),
M1-data.md, M2-model-layout.md, M3-painters-exports.md, M4-record-tests-docs.md, shot/msproject.webp (Read).
Paths below are under src/schedule_forensics/ unless they start with tests/, tools/, docs/.

## 0 Code I re-opened myself (the maps are testimony; these are the lines the design rests on)
- web/lodestar_schedule.py:794-835 `_done_part` — share = (Stop-Start)/(Finish-Start) of the INSTANTS, rounded to k whole
  drawn days; reads only `std:Stop`, Start, Finish. No segment, no Resume. CHECKED.
- reports/onepager.py:3315-3339 `shade_shows`, 3342-3349 `progress_x` (ONE x: `a + part*(b-a)` held to the drawn bar),
  4418-4426 `_timeline.draw` (one `shaded` x per item), 3295 `PROBE`'s legend constant `PROGRESS_LEGEND`, 1657
  `ADDED_2_5_ITEMS = ("progress","progress_x","slack","done_part")`. CHECKED.
- web/static/lodestar_slide.js:138-154 `clipped` (ONE clip band) / `finishedPart` (span x0..progress_x, mark px-1..px).
  reports/pptx.py:1464-1489 `_finished_part` (ONE freeform `Done part:`), reports/pdf.py:959-977 `_finished_part`
  (ONE `pg.clipped((p.x0, px), …)`). CHECKED.
- reports/schedule_read.py:1113-1146 `_refuse_unread_assignments` — `continue` on `resource_uid < 0` (1120); nothing read
  into the model. importers/mspdi.py:1276-1277 the product's same skip. CHECKED.
- tools/mpxj/MpxjToMspdi.java:100 `writer.setWriteTimephasedData(true)` — the split data is ALREADY in the XML. CHECKED.
- lodestar/mpp_bridge.py:1412 `_run_converter` returns `output.read_bytes()` (1467) — the XML only; the `.views.json`
  sidecar is never read by LODESTAR. CHECKED.
- reports/session_payload.py:86-111 FORMATS (1,2,4), `VALUES_WIDTH = 12`; 248-265 `_values_row` (12th cell only with a
  done part); 714-721 `_values_of` refuses `> VALUES_WIDTH` "wider than twelve cells", star-unpacks the LAST cell as the
  done part. CHECKED.
- reports/onepager_compare.py:850 / 920 `current_done_part=it.done_part` (from the CURRENT item), 1606-1614
  `current_shade` (Compare's one legend/span decision). CHECKED.
- reports/onepager.py:2584 `place_runs(..., solid: bool = True)` — the existing "nothing inside a non-solid bar" seam
  (2612, 2652, 2678, 2703). CHECKED (signature and branches only; not run).

## 0b A probe of my own (read-only, scratch script build/splits/gapprobe.py on out/Large_Test_File.xml)
Type-2 (actual work) blocks with no <Value> or PT0H0M0S, any ResourceUID, against the task's Stop:
- 29 tasks carry such a block (M4 measured 29 on the committed fixture too — same count).
- 19 are non-summary, IN PROGRESS, with a no-work block BEFORE their Stop -> today shaded across a no-work stretch.
- 10 are COMPLETE (100 %) -> today shaded WHOLE (done_part 1.0, lodestar_schedule.py:815-816) across their gaps too.
  (e.g. UID 621: 325 zero blocks; 5259: 20; 5767: 46 — many-gap bars exist.)
- The operator's four: 6997, 5541, 5540, 5543 are all among the 19. UID 3948 (95 %, Stop 2025-01-03, 2 blocks) is among
  them — M4 places 3948 in F3's "Honeycutt" real-file pair (tests/reports/test_onepager_deck_exports.py:286-295, 355).
- This rule (zero blocks only) misses holes BETWEEN blocks (5541/5540's Stop->Resume hole; M1 §3c) — it is a lower bound
  for "shaded across no work", not the shipping rule. MPXJ says 34 split tasks (splitprobe.txt:83).

## 1 LAW 2 TODAY (three sentences)
On UID 6997 the head shades one continuous span from 2024-11-01 to the data-date line at 2025-02-07 (done_part 0.736842 =
k 98 of 133 drawn days; PROBE §3/§4, `_done_part` + `progress_x` above), under the legend "Shaded: work done through the
Stop date". The file records NO work from 2024-11-04 through 2025-01-03 (the assignment's Type-2 block with no <Value>;
MPXJ `getWorkSplits` = [2024-11-01] [2025-01-06..2025-03-14]), and MS Project draws its progress line only on 2024-11-01
and on 2025-01-06..2025-02-07 with a dotted stretch between (screenshot, PROBE §1). So YES: the head's shading states
work on about nine weeks (61 calendar days) the file records none — the END point matches MS Project on 8 of 8 tasks,
what lies between does not — on 4 of the operator's 15 visible rows and on 29 tasks of the file (19 in progress + 10
complete, §0b), so ruling 24 ("match how Microsoft Project does it") is not met on split tasks whether or not a gap is
drawn.

## 2 THE OPTIONS — each a complete answer to "what ships"
Common to all three (the DATA ROUTE, M1 §5(b)): LODESTAR's own std-lib reader (reports/schedule_read.py) reads the
assignment Type 1 / Type 2 TimephasedData the converter ALREADY writes, INCLUDING the unassigned booking
(ResourceUID -65535: all four operator split bars live there), and derives per task the worked SEGMENTS with a
calendar-aware rule: split at a zero-work Type-2 block AND at a hole between consecutive blocks that holds a working day
of the task's calendar (M1 §3c: this rule = 33 of MPXJ's 34; 4 of 4 operator bars to the day). The PRODUCT is NOT touched
(`importers/mspdi.py`, `Assignment.work_pieces`, `engine/cpm.py:823-875` stay byte-identical — work_pieces is a CPM input;
LAW 2 parity). `tools/mpxj/**` does NOT move; the nine installers do NOT move (no SF_MPXJ_REF change); the bridge does
NOT move. MPXJ's `Task.getWorkSplits()` (javap-confirmed, PROBE §2) is used ONLY as an independent ORACLE in tests, never
as the source. Rejected routes: Stop/Resume alone (names one gap, misses 6997's only gap — M1 §5(c)); a converter sidecar
of getWorkSplits (exact, but moves tools/mpxj + nine installers + manifest tests, and a .mpp and the same schedule saved
as .xml would draw differently — M1 §5(d1)).
The SHADING RULE (all options that shade a split bar): R1 of M2 §3 — the done POINT is unchanged (done_part, its number,
the record's 12th cell, every L-15/L-15a/L-16 pin keep their meaning); what is shaded is [bar start, done point] ∩ the
worked segments. On the four operator bars this is MS Project's dark line to the day (M2 §3; to be re-proven, P5).

### Option A — FULL: gaps on every slide, every painter, the record, Compare too (2.5.0)
- WHAT SHIPS: every split schedule task is drawn as solid worked segments joined by a thin dotted line in the bar's own
  hue at mid-height (MS Project's look), on the Timeline AND on Compare's CURRENT bar, in the studio/print SVG, the PPTX
  and the PDF; shading only on worked segments up to the done point; ONE done mark at the done point (ruling 22); a key
  entry for the dotted stretch (words: the operator's, Q4); the record carries the segments so every restore door
  (pptx / pdf / xlsx) redraws the same gaps; the Compare PRIOR ghost stays ONE dashed outline (a dotted gap inside a
  dashed ghost is illegible — M2 §5) unless the operator says otherwise; a Compare row whose only change is its split is
  still UNCHANGED (dates-only status, onepager_compare.py:464-471) unless the operator says otherwise (Q5). The XLSX list
  and the DATA drawer gain nothing (they carry no percent today; onepager.py:4832 "gains none"). POLARIS²'s own painters
  (static/onepager.js, onepager_compare.js) never receive a schedule item (M3 §5: web/onepager.py never calls
  lodestar_schedule) — untouched, and their H_CENSUS must not move.
- FILES (from the maps): reports/schedule_read.py (`SchedTask` new field; a segment reader beside
  `_refuse_unread_assignments`, which must then also VALIDATE the unassigned bookings it starts reading);
  web/lodestar_schedule.py (`document` 180-224 puts segments on the item); reports/onepager.py (`OnePagerItem` new LAST
  field, default `()` = one segment; `Placed` new LAST fields: solid runs + shaded runs + gap runs in x, joined to
  `ADDED_2_5_ITEMS`; `_timeline.pack` 4246-4310 clip to the window; `draw` 4418-4426; `shade_shows` segment-aware;
  `place_label`/`place_runs` no inside text over a gap via the `solid` seam; legend head 4203-4218);
  reports/onepager_compare.py (`CompareRow` current segments, `from_current`/matched rows 828-922, `_compare.shape`
  1757-1776, draw 2229-2253, `current_shade` 1606, `PlacedCompare` last fields); web/static/lodestar_slide.js (`paint`
  349-357, `clipped` -> list of bands, `finishedPart`, `legend` 214-246); web/static/lodestar_studio.css (a `.lss-gap`
  rule, tokens only: stroke `var(--viz-N)`, dasharray); reports/pptx.py (`_timeline_slide` 1712-1725, `_compare_slide`
  2076-2089, `_finished_part` 1464-1489 as ONE multi-path freeform, `hline` 728-737 + a `dash` kw, both legend loops
  1745-1790 / 2133-2192); reports/pdf.py (`_timeline_page` 1212-1222, `_compare_page` 1381-1392, `_finished_part`
  959-977 + `clipped` 407-434 as a union clip, `hline` 501-510 + dash, `_legend_glyph` 1013-1069);
  reports/session_payload.py (`VALUES_WIDTH` 13, `VALUES_HEADERS` + one heading, `_values_row`, `_values_of` 686-783
  + validation mirroring the done part's 760-774); web/onepager_actions.py:814 (fallback record line moves with the
  constant — must stay gap-less: alt-text facts carry no segments); lodestar/LODESTAR.pyz rebuilt; docs: CONTRACT D6
  amendment + R-78 ruling entry, lodestar/README.md, the 2.5 ADR section, LESSONS.
- SUB-STAGES (builder Opus high each; verifiers per ADR-0564):
  A0 ORACLES, red first — MPXJ getWorkSplits table by UID from the COMMITTED intake `Large_Test_File.mpp` /
     `tests/fixtures/golden/fuse_ltf/Large_Test_File.mspdi.xml.gz` (never the operator's private .mpp); the screenshot's
     9-segment pixel table as hand literals; red tests on the head (one solid bar, continuous span). First verifier Fable
     (numbers oracle), second Fable.
  A1 DATA (NUMBERS / LAW 2) — reader + item field. Fable first + Fable second.
  A2 TIMELINE LAYOUT + 3 PAINTERS + page-space oracle taught from FILE dates (not the layout's runs). Fable first (geometry
     is numbers: ruling 24), Fable second; render-verify in all four views.
  A3 RECORD (LAW 1 + NUMBERS) — 13th cell, three doors, validation. Fable first + Fable second.
  A4 COMPARE — current bar runs + shading; ghost decision; legend on Compare. Fable first + Fable second.
  A5 DOCS + ARCHIVE + 3.10 — Sonnet for text-only under the anti-weakening check; Opus re-verify (the .pyz).
- SIZE: 6 sub-stages. Wall clock (calibrated on the finished-part feature: G1 e3c2e81 2026-12-06 07:34 -> G3 d20f393
  2026-12-07 09:37 for D2a/b/c/p/t, plus its own later re-check): about 3-5 working days including verify/fix loops;
  honest range 2.5-6 days.
- TESTS THAT MOVE (M4 §2, M3 §7): test_onepager_progress_layout.py:163-176 (ADDED_2_5 names, last fields, CompareRow last
  two), test_onepager_date_runs.py:185/887, test_onepager_window.py:335 strip, test_onepager_progress_exports.py:682-770
  ("one span per item", order pins) and :1082 (LAW 1 `_reset` gains the new field), test_onepager_painters_render.py
  976-995, test_onepager_deck_exports.py:355 F3_DIGESTS (3948 is split — EXPECTED to move if drawn; a lead note),
  :1147, test_session_payload_done_part.py:267 (13-cell refusal INVERTS to 14), test_session_payload_schedule.py:595-599
  / :1426, page_space_oracle.py:892/1140/1197/1556-1583, test_lodestar_progress_browser.py:236-241/521-527,
  test_lodestar_studio_browser.py:155/1356-1381, test_lodestar_page_space_browser.py:343-406, test_schedule_read.py,
  test_lodestar_pyz.py (rebuild), round_site_ledger (only if a new `round(` appears). MUST NOT MOVE:
  test_record_2_2.py (Excel world), H_CENSUS in tests/lodestar/test_lodestar_deck_browser.py:40 and
  tests/web/test_onepager_deck_browser.py:167, SWITCH_OFF digest (field stripped via ADDED_2_5), every parity test.
  Every changed assert carries a lead note (ADR-0564 anti-weakening).
- WHAT COULD FAIL: the 34th task (rule = 33/34) is a class the rule misses; many-gap bars (621: 325 blocks) draw hundreds of
  sub-point gaps — a minimum-gap rule is owed and is itself a LAW 2 choice; inside labels move off split bars and can
  change pagination on real decks; the PPTX multi-path custGeom / PDF union clip render differently in PowerPoint vs
  LibreOffice (UNVERIFIED, M3 §12); the Compare ghost and "is a split a change" questions stall A4; 2.5.0 slips by days
  while stage E's owed items (print guard R-79, xlsx marking, translate-off) also wait.

### Option B — THE SMALLEST TRUE SLICE for 2.5.0: the Timeline complete, Compare honest but plain
- WHAT SHIPS: A's Timeline in full (data, layout, studio/print SVG, PPTX, PDF, key entry, record with the 13th cell and
  its three doors, docs). Compare in 2.5.0: draws NO gap, and its CURRENT bar is NOT SHADED when the row's segments put a
  gap before its done point (rule "Compare withholds": `current_shade` returns None for such a row; the Complete check
  still shows; the record already carries the segments for both documents, so the later Compare build needs no record
  change). README says in words: "On the Compare slide a bar whose work stopped part-way is drawn whole and unshaded in
  2.5.0; the Timeline slide shows its gaps." Compare's gaps follow in 2.5.1 (A4) after the operator's Q5 / ghost answer.
- IN: A0, A1, A2, A3, A5 + the Compare-withholds rule (a few lines in onepager_compare.py + CompareRow one field).
  OUT: A4 (Compare gaps/run shading, ghost gaps, split-change status), any XLSX/drawer column, POLARIS² painters.
- DATA ROUTE / installers: as common (no tools/mpxj, no installers).
- SUB-STAGES: B0 = A0; B1 = A1; B2 = A2 + Compare-withholds (Fable first + second); B3 = A3; B4 = A5. 5 sub-stages.
- SIZE: about 2-4 working days; honest range 2-5.
- TESTS: A's list minus Compare-geometry pins; CompareRow last-field pin (test_onepager_progress_layout.py:175) still
  moves (one field).
- WHAT COULD FAIL: everything in A except A4's; plus a visible inconsistency between the two slides of ONE build (Timeline
  gaps vs Compare whole-and-unshaded) that the operator may read as a bug; withheld shading on Compare's COMPLETE split
  bars (they show the check but no tone).

### Option C — 2.5.0 draws NO gap and does not shade across one (gaps in a later version)
- THE RULE (named): "A task IN PROGRESS whose file records a stretch of no work between its Start and its Stop is drawn
  UNSHADED (done_part None -> no span, no mark, the record writes 11 cells); a COMPLETE task keeps its whole shading and
  its Complete check; no gap is drawn anywhere; the README says so in words." (Why complete tasks keep their tone: an
  unshaded bar with a Complete check reads as a contradiction; why in-progress ones lose it: today's span claims work on
  days the file says had none.)
- IN: the A1 reader (built to return segments, so the later version reuses it), `_done_part` consults it, a README
  sentence, CONTRACT note. OUT: every layout, painter, record and Compare change.
- FILES: reports/schedule_read.py, web/lodestar_schedule.py, docs; .pyz rebuild. Nothing in onepager*/pptx/pdf/
  session_payload/JS.
- SUB-STAGES: C0 = A0 (reduced: the reader oracle only); C1 = reader + `_done_part` (Fable first + second); C2 docs + .pyz.
  3 sub-stages; about 0.5-1.5 working days.
- TESTS: test_schedule_read.py, tests/lodestar/test_lodestar_schedule.py, test_onepager_schedule_model.py (done_part None
  on split tasks); F3_DIGESTS moves only if 3948 is drawn (one span less); no ADDED_2_5 pin moves.
- WHAT COULD FAIL / WHY IT IS WEAK: it removes the shading from 4 of the 8 progress bars the operator is looking at (6997,
  5541, 5540, 5543) and from 19 tasks of the file — the very thing their Q14 message asked to SEE; an unshaded bar at
  51-95 % under the key "Shaded: work done through the Stop date" also misleads (it reads as "no work done"); and the
  complete split bars stay shaded across their gaps (10 on this file).
- A FOURTH POSSIBILITY, not an option to build: D = ship 2.5.0 exactly as the head draws (continuous shading) and say so
  in the README. Zero build; the LAW 2 mismatch of §1 stays, named.

## 3 RECOMMENDATION — B (if the operator says "in 2.5.0"); and in EVERY case build B0 + B1 first
B is the smallest slice that is true on its own: the Timeline the operator showed us matches MS Project on all four split
bars (segments, gaps, broken progress line, done point), the record restores what was exported, and no slide of the build
shades a stretch the file records as no work (Compare withholds rather than lies). It keeps the product, the converter and
the installers untouched, keeps every done_part number and pin, and leaves Compare's two open operator questions out of
the 2.5.0 path. B0 + B1 (oracles + reader) are owed under every answer — A, B and C all stand on them, and their premises
(P2, P3, P9) decide feasibility before any layout or painter edit. If the operator says "later", my default is D (today's
drawing + a README sentence), not C: C removes true shading the operator asked to see in order to remove a false stretch,
and leaves complete bars wrong anyway — but D vs C is a LAW 2 trade the lead must rule (see lead_ruling_needed).

### The three strongest reasons B is wrong (my own attack)
1. B ships a build whose two slides disagree about the SAME task (gaps on the Timeline, a whole unshaded bar on Compare).
   For a testimony tool, an inconsistency inside one deck may cost more credibility than a consistent-but-imperfect
   drawing (D); and A4 is maybe one sub-stage more (the painters' run drawing is shared code), so B may save less than it
   costs. Counter-test: price A4 after B2 lands (the shared helper either covers PlacedCompare or it does not).
2. The calendar-aware gap rule is a NEW NUMBERS rule in a reader that today promises to read "as the product reads it"
   (schedule_read.py:1113-1114) — B makes LODESTAR read MORE than the product (unassigned bookings), so POLARIS and
   LODESTAR stop seeing the same file, and a 33-of-34 rule may hide a class (intraday holes, multi-booking tasks) that
   draws a gap MS Project does not, or misses one it does — the exact "fast wrong picture" LAW 2 forbids. If P2 cannot be
   closed to 34/34 (or the 34th explained as a class MS Project also doesn't draw), B is unsafe and D is the honest ship.
3. It enlarges 2.5.0 at the worst moment: stage E's verify/fix round and four owed items (R-77's print guard / xlsx
   marking / translate-off, R-79's F1) are still open; adding ~5 sub-stages that move ~17 test files, three painters and
   the record format re-opens surfaces stage E just re-checked, and the build's own lesson (QC-3) is that late premises
   fail. And the operator has not said WHEN (R-78): a design that assumes 2.5.0 may be answering a question they will
   answer "later".

## 4 PREMISES TO TEST BEFORE ANY EDIT (QC-3) — each with the probe that would refute it
P1 MPXJ getWorkSplits agrees with MS Project's drawn segments on all four split bars (9 segments). STATUS: survived once
   (PROBE §2, to the day). Re-run as a committed oracle in A0.
P2 A calendar-aware gap rule in LODESTAR's std-lib reader reproduces MPXJ's getWorkSplits on EVERY split task of the file
   (34), to the day. Probe: extend scratch SplitProbe.java to dump all 34 UIDs + ranges over the WHOLE file; a scratch
   Python rule over out/Large_Test_File.xml with each task's calendar; diff. M1 got 33 — the 34th must be named and
   explained before B1.
P3 The committed, non-CUI intake (`00_REFERENCE_INTAKE/.../Large_Test_File.mpp` and/or
   tests/fixtures/golden/fuse_ltf/Large_Test_File.mspdi.xml.gz) carries the same four split tasks with the same blocks,
   so no test needs the operator's private file. Probe: `gzip -dc … | python` block dump for UIDs 6997/5541/5540/5543 +
   MPXJ on the intake .mpp; compare with splitprobe.txt.
P4 A task with ONE segment moves no byte of any export or digest. Probe after the field exists (in a copy): run Z_DIGESTS,
   SWITCH_OFF_POPULATION_SHA256, _MAIN_BYTES, F3_DIGESTS, test_record_2_2, both H_CENSUS; then the converse — BEFORE any
   edit, list which digest cases contain a split task at all (3948 in F3's Honeycutt pair: confirm whether it is on the
   drawn K=1 page); only those may move.
P5 R1 (shade = [start, done point] ∩ segments) equals MS Project's dark line on all four split bars to the day. Probe: hand
   arithmetic from k (PROBE §4) and the segments vs PROBE §1's pixel runs (6997 D 1279-1281 + 1500-1608; 5541 D 938-1281 +
   1393-1516; 5540 D 938-1131 + 1219-1516; 5543 D 938-1516 + 1527-1608).
P6 A drawn-day convention exists that matches the screenshot ±1 day on all 9 segments / 5 gaps AND keeps the done point on
   a segment end where MS Project's line ends there (5541/5540 at 2025-01-10). Candidate: segment [d1,d2] drawn
   x(d1)..x(d2) like the bar, a one-day segment floored (6997's 2024-11-01 is otherwise 0 pt). Probe: compute all 9 x-runs
   at the slide's 2.10101 pt/day and compare to the screenshot's day reading.
P7 The record: a 13th cell is refused BY NAME by every HEAD-era reader and released 2.4.0 refuses format 4 by name (M4
   measured both); a 13th behind a blank 12th survives the Excel trailing-blank trim (`_sheet_rows`
   session_payload.py:1138-1148). Probe: M4's one-line restore probe with a 13-cell row; an xlsx round-trip in scratch.
P8 What LODESTAR receives from the bridge already carries the TimephasedData (no sidecar, so no temp-folder question):
   `mpp_bridge.convert` on the intake .mpp in a scratch dir; count <TimephasedData> under -65535 bookings; size stays
   under MAX_SCHEDULE_BYTES (64 MiB; 23.2 MB measured). (The "sidecar survives the bridge's temp-folder rules" premise is
   moot on route (b); it is FALSE today for route (d1): `_run_converter` returns the XML only, mpp_bridge.py:1467.)
P9 Reading the unassigned bookings raises NO new refusal on any committed MSPDI/.mpp golden (11 goldens + intake). Probe:
   a scratch copy of schedule_read with the reader prototype, `read_mspdi` over every committed schedule file; zero new
   ScheduleError.
P10 MS Project's own "Save as XML" writes Type 1/2 blocks for an unassigned task. UNVERIFIED and not testable here (no
   MS-Project-saved split XML in the tree; Microsoft's pages don't say — M1 §4). Settles only on the operator's machine;
   the design must draw an .xml with no blocks exactly as today (own fixture).
P11 Parsing the extra blocks keeps upload time acceptable. Probe: time `read_mspdi` on out/Large_Test_File.xml with and
   without the prototype (head: upload 303 in 6.9 s, PROBE §3).
P12 Split tasks at 0 % exist (remaining-only gaps) — so a row with segments and NO done part (blank 12th + 13th) is a real
   case. Probe: percent of each of MPXJ's 34 split UIDs.
P13 Many-gap bars are real splits, not a writer artefact: MPXJ's split count for UIDs 621 / 5259 / 5767 equals the merged
   zero-block runs; and what a sub-point gap draws (a minimum-gap rule is then a ruling). Probe: SplitProbe on those UIDs.
P14 The product stays untouched: `git diff --stat origin/main -- src/schedule_forensics/importers src/schedule_forensics/
   engine` empty after every sub-stage; `pytest -m parity` unchanged.
P15 Compare withholding (B) is reachable from the item alone: `from_current`/matched rows (onepager_compare.py:850, 920)
   see the CURRENT item, so a segments field on OnePagerItem reaches CompareRow with no record change. Probe: read +
   a scratch restore of a Compare record with segments.

## 5 QUESTIONS ONLY THE OPERATOR CAN ANSWER (plain sentences, each with a default)
Q1 Should the gaps come in LODESTAR 2.5.0 (about two to four more working days before 2.5.0 is ready), or in the next
   version after it? Default: the next version (nothing is built until you say).
Q2 Until the gaps are drawn, a bar like 6997's is shaded straight across the weeks where no work happened; should 2.5.0
   keep that shading and say so in the instructions, or leave such bars unshaded? Default: keep it and say so.
Q3 Should the Compare slide (old version beside new) show the gaps too, at the same time as the Timeline slide? Default:
   the Timeline first; Compare in the next version, with such bars unshaded on Compare until then.
Q4 Should the slide's key explain the dotted stretch, and in what words? Default: yes, "Dotted: work stopped".
Q5 On the Compare slide, if a task's gap appeared, moved or closed between the two versions but its start and finish did
   not change, should it be listed as changed? Default: no (only date moves count, as today).
Q6 Do you ever give LODESTAR a schedule saved from MS Project as an .xml file instead of the .mpp? Default: no, always the
   .mpp (an .xml that carries no gap information is drawn as today).
Q7 Is it fine for a saved PowerPoint, PDF or Excel file to remember the dates where work stopped, so reopening it redraws
   the gaps? Default: yes (it already remembers each bar's dates).
