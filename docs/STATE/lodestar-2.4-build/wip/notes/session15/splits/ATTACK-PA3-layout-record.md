# ATTACK-PA3 — the DRAWING and the RECORD (premises P4, P5, P6, P7, P15) — plan attacker, 2026-12-10
Tree attacked: `build/wt/OP` (detached, HEAD c664873; `git status` clean before and after; no tracked file edited).
Every probe lives in `build/splits/probes/PA3/` (each script's docstring says PROBE ONLY). Copy experiments ran in
`probes/PA3/cp/` (a `tar` copy of the tree WITHOUT its `.git` link, so no git command there can touch the worktree).
`schedule_forensics.__file__` was printed by every run: under `wt/OP/src` for head probes, under `probes/PA3/cp/src` for
copy probes, under `probes/PA3/rel240/LODESTAR.pyz` for the released-2.4.0 probe. One python process at a time.
PA1's findings file did not exist when I ran; I used PA1's MPXJ dumps (`probes/PA1/fx/fuse_ltf_Large_Test_File.txt`,
`probes/PA1/op_mpp.txt`) as the split oracle — MPXJ, not our rule — and the zero-work-block test as a second witness.
Its fixture XML is byte-identical to the committed fixture (sha256 e42a0a5d… both, measured).

## SUMMARY
| premise | verdict | one line |
|---|---|---|
| P4 | FELL | Default fields move nothing, but the design's record heading ("Segments", VALUES_WIDTH 13) moves the Excel export of EVERY schedule (4 F3 cases, 3 with no split); F3 is the only named pin that holds a split task (3948) |
| P5 | SURVIVED (conditional) | R1 under the bar's own day convention gives MS Project's dark runs within a day on all four bars, but only with a floor: 6997's one-day first segment is 0 pt wide otherwise |
| P6 | SURVIVED for convention (i) + a floor; FELL for convention (ii) | (i) x(d1)..x(d2) keeps the done point ON seg2's end for 5541/5540 (517.49 = 517.49); (ii) x(d1)..x(d2+1) leaves 2.11 pt of seg2 unshaded past the done point |
| P7 | SURVIVED (with a new false premise beside it) | 13 cells and format 4 are refused by name (head / 2.4.0); a blank 12th + a 13th survives the xlsx trim; BUT in the build the Excel door silently cuts a 14th cell (RESTORE_COLUMNS = 13) and restores the row |
| P15 | SURVIVED (wording false) | A restored Compare reaches current_shade from item-level segments through pptx/pdf/xlsx, ONLY because the 13th cell rides on the CURRENT list; with the cell dropped the restore shades where the live slide withheld |

---------------------------------------------------------------------------------------------------------------------

## P4 — "A task with ONE segment moves no byte of any export or digest"

### (a) BEFORE any edit: what each pin hashes, and whether a split task is in it
Read in the code, and measured where stated:
| pin | what it hashes (input) | split task in it? |
|---|---|---|
| `Z_DIGESTS` test_onepager_progress_layout.py:186 | 3 hand-built MSPDI plans (`test_onepager_schedule_tables._mspdi/_task`: no `<Assignment>`, so no TimephasedData) → layout JSON less ADDED_2_4/2_5, pptx bytes, pdf bytes | NO (no assignment → no block → no segment under any reader rule) |
| `SWITCH_OFF_POPULATION_SHA256` test_onepager_date_runs.py:1735 | 648 slides of `page_space_population` timeline/compare cases = Excel lists (`twin_xlsx`) → `asdict(layout)` less ADDED_2_4/2_5 | NO (Excel lists carry no schedule) |
| `_MAIN_BYTES` test_onepager_painters.py:1577 | 8 subjects of the same Excel population → pptx/pdf bytes | NO |
| `test_record_2_2.py` | a Unique-ID Excel list (Timeline) + a pair (Compare) → carriers, restored session, six exports | NO |
| both `H_CENSUS` (tests/lodestar/test_lodestar_deck_browser.py:40, tests/web/test_onepager_deck_browser.py:167) | the EXAMPLE Excel lists' served DOM | NO |
| `F3_DIGESTS` test_onepager_deck_exports.py:355 | 35 K=1 cases: record_2_2 (Excel), every 20th deck-population case (Excel), two synthetic schedules (`deck_population._tasks`: SchedTasks with no assignment), and the COMMITTED `golden/fuse_ltf/Large_Test_File.mspdi.xml.gz` flagged "Plng Pkg" and "Honeycutt" → pptx/pdf/xlsx bytes | YES — exactly one task |
Probe: `p4_f3_population.py` (builds the two real-file docs exactly as `_f3_sessions` does; MPXJ dump of the same bytes).
```
cd wt/OP && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=…/OP/src:…/OP/tests python probes/PA3/p4_f3_population.py wt/OP probes/PA1/fx/fuse_ltf_Large_Test_File.txt
MPXJ split tasks in fixture: 43
zero-work T2 block tasks in fixture: 29
Plng Pkg: 46 items; split (MPXJ k>1 or zero block): 0
Honeycutt: 75 items; split (MPXJ k>1 or zero block): 1
    ('3948', '6ze4BjeYc1B5uifD0Fqa', date(2024,2,19), date(2025,2,25), 95.0, 0.857527, 4) mpxj-split zero-block
```
MPXJ on 3948 (PA1 dump line 1306): FOUR segments 2024-02-19..11-01 | 2024-11-27 (ONE day) | 2024-12-31..2025-01-03 |
2025-02-11..02-25; Stop 2025-01-03 17:00 (= a segment's end, like 5541/5540). The test asserts Honeycutt is K = 1 and
`_old_export` asserts no left-off → 3948 IS on the drawn page. So the design's "3948 … confirm whether it is on the drawn
K=1 page" is settled: it is. It is in progress (95 %), shaded today (done_part 0.857527), and it carries a ONE-DAY
segment — a pinned real-file instance of 6997's trap.

### (b) In a scratch copy, the design's new LAST fields with their defaults — which pins move?
Patch (`patch_v1.py`, copy only): `OnePagerItem.segments = ()` last; `Placed` and `PlacedCompare` gain `solid_runs`,
`shaded_runs`, `gap_runs` = `()` last; all three joined to `ADDED_2_5_ITEMS`; `CompareRow.current_segments = ()` last.
Runner `run_pins.sh` → `pins_v1.log`, `hcensus_v1.log`:
```
test_added_2_5_is_the_four_new_fields…  FAILED (expected: the names pin, a lead note per the design)
Z1 Z2 Z3                                3 passed
switch_off_is_the_pinned_2_2_population 1 passed
mains_bytes (8 subjects)                8 passed
test_record_2_2.py                      22 passed
fitting_deck_exports_the_old_bytes      3 passed (pptx, pdf, xlsx)
H_CENSUS lodestar /onepager, /onepager-compare; web timeline, compare   4 passed
```
TEETH (each pin seen RED under a variant, `variant.py` + `run_variants.sh` → `pins_variants.log`):
- v2a — the Placed fields NOT in ADDED_2_5: Z1/Z2/Z3 FAILED (`a06a329d15f… != 37b1018de4c…`), SWITCH_OFF FAILED
  (`45f3f70c752e… != e20e78d622b7…`); mains/record_2_2/F3 pass (painters read nothing new). The strip is load-bearing.
- v2b — 3948 given its MPXJ segments + the writer's 13th cell (no heading change, NOTHING drawn): F3 pptx, pdf, xlsx
  all FAILED; Z, SWITCH_OFF, mains, record_2_2 pass. The record alone moves F3 — before any drawing.
- **v2c — ONLY the design's record constants: `VALUES_WIDTH = 13`, `VALUES_HEADERS + ("Segments",)`; no item has a
  segment anywhere: F3 xlsx FAILED** (`AssertionError: xlsx`); pptx/pdf pass; Z, SWITCH_OFF, mains, record_2_2 pass.
  Per case (`p4_f3_ident.py`, v1 vs v2c, `f3_v1.txt` / `f3_v2c.txt`): the xlsx digest moves on EXACTLY the four
  schedule cases, pptx on none:
  ```
  schedule-30-tasks-3-lanes-0-extras  xlsx 91b4e834bfa2 -> c6ced47fe0d8   pptx 2fe43a9d13e9 = 2fe43a9d13e9
  schedule-30-tasks-3-lanes-6-extras  xlsx 1a79446a4248 -> 644c98e6f8b7   pptx unchanged
  large-test-file-Plng Pkg            xlsx cc4e0c2963d5 -> a7a4dbe72cd0   pptx unchanged
  large-test-file-Honeycutt           xlsx cbf700d6b69f -> f7d64761b472   pptx unchanged
  ```
  Cause (read): `session_payload.payload_tables` :857-858 writes `Table(SCHEDULE_SHEETS[slot], VALUES_HEADERS, values)`
  for EVERY derived list — the header row is unconditional.

VERDICT P4: **FELL.** True for the layout, the PowerPoint and the PDF (default fields move nothing; the strip has teeth);
FALSE for the Excel export: the design's own record change (A3/B3: "VALUES_WIDTH 13, VALUES_HEADERS + one heading")
moves the "Schedule (restore)" sheet of EVERY schedule's workbook, split or not — 3 of the 4 moving F3 cases hold no
split task at all. WHAT IS TRUE INSTEAD: "no byte moves for a one-segment task" holds only if the heading is written
conditionally (a 13th heading only on a list one of whose rows carries segments — the 12th cell's own rule applied to
the heading row) OR the lead accepts that every schedule workbook moves (G1's "Done part" heading is the precedent: it is
unconditional too) and F3's xlsx pin moves with a lead note naming the four cases. WHAT IT CHANGES: B3 must choose one
of those two before its first edit; the design's MUST-NOT-MOVE list is right (none of those moved), and its expectation
for F3 must be widened from "3948, if drawn" to "pptx/pdf/xlsx the moment 3948's segments are recorded (drawn or not),
and xlsx on every schedule case if the heading is unconditional".

---------------------------------------------------------------------------------------------------------------------

## P5 — "R1 (shade = [start, done point] ∩ worked segments) = MS Project's dark line on all four bars, to the day"
## P6 — "a drawn-day convention exists that matches ±1 day on 9 segments / 5 gaps and keeps the done point on a segment end"
Probe: `p56_hand.sh` (date + awk only; `p56_hand.out`). Slide scale from PROBE §3: x(d) = 112 + days(d − 2024-07-01)
× 832/396 (2.10101 pt/day); checked: x(2024-07-01) = 112.00, x(2025-08-01) = 944.00, x(2025-02-07) = 576.32 (= the head's
data-date line). Screenshot: PROBE §1's runs, converted with PROBE §1's own calibration (px = 769.483 + 3.34796 × days
from Sun 2024-06-02; ±0.3 day per px; right edges overdrawn ~0.5 day). I Read `crop-bars.png` myself: four split rows,
a one-day block then a dotted run on 6997, two dotted runs on 5541/5540, a short dotted run on 5543, the dark line
broken at every gap — as PROBE §1 says; I did NOT re-measure pixels (UNVERIFIED by me: the pixel numbers are PROBE's).
Done points (PROBE §4, k by hand): 6997 k 98 → 2025-02-07; 5541 / 5540 k 172 → 2025-01-10; 5543 k 200 → 2025-02-07.

Convention (i) = the bar's own: segment [d1, d2] drawn x(d1)..x(d2) (every date at its 00:00). Convention (ii) =
x(d1)..x(d2 + 1) (end of the last worked day).
```
6997 seg1 2024-11-01           (i) 370.42..370.42 w=0.00 | (ii) 370.42..372.53 w=2.11 | shot 1279..1282 = 11-01..11-02(0.08)
6997 gap  2024-11-04..01-03    (i) 376.73..502.79        |                            | shot 1283..1499 = 11-02..01-05
6997 seg2 2025-01-06..03-14    (i) 509.09..649.86        | (ii) ..651.96              | shot 1500..1727 = 01-06..03-15(0.00)
6997 shaded2 01-06..02-07      (i) 509.09..576.32        | (ii) ..578.42              | shot D 1500..1608 = 01-06..02-07
5541 seg1/D 07-22..11-01       (i) 156.12..370.42        | (ii) ..372.53              | shot 938..1281 = 07-22..11-01
5541 seg2/D 12-05..2025-01-10  (i) 441.86..517.49        | (ii) ..519.60              | shot 1393..1516 = 12-05..01-10
5541 seg3   02-25..03-03       (i) 614.14..626.75        | (ii) ..628.85              | shot 1667..1689 = 02-25..03-03
5540 seg1/D 07-22..09-17       (i) 156.12..275.88        |                            | shot 938..1131 = 07-22..09-17
5540 seg2/D 10-14..2025-01-10  (i) 332.61..517.49        | (ii) ..519.60              | shot 1219..1516 = 10-14..01-10
5540 seg3   02-11..03-03       (i) 584.73..626.75        |                            | shot 1620..1689 = 02-11..03-03
5543 seg1/D 07-22..2025-01-10  (i) 156.12..517.49        | (ii) ..519.60              | shot 938..1516 = 07-22..01-10
5543 gap    2025-01-13 (1 day) drawn (i) 517.49..525.90 = 4 days (01-10..01-13) | (ii) 519.60..525.90 = 3 days | shot 1517..1526 = 01-11..01-13
5543 shaded2 01-14..02-07      (i) 525.90..576.32        |                            | shot D 1527..1608 = 01-14..02-07
```
R1 under (i), the shaded runs: 6997 [370.42, 370.42] (ZERO wide) + [509.09, 576.32]; 5541 [156.12, 370.42] +
[441.86, 517.49]; 5540 [156.12, 275.88] + [332.61, 517.49]; 5543 [156.12, 517.49] + [525.90, 576.32]. Every left
edge is the screenshot's day; every right edge (segment end, done point) is at 00:00 of its day — 17 h before the file's
17:00, i.e. 0.78–1.08 day before the screenshot's last bar pixel (that pixel is itself overdrawn ~0.5 day). That is
EXACTLY the deviation the head already ships on every bar's finish (6997's bar end x(03-14) vs px 1727: 1.00 day) and on
every done point (PROBE §4 accepted it): no new deviation class.

- 6997's ONE-DAY first segment: (i) 0.00 pt — the segment AND its shading vanish; a 3-pt floor (the bar's own
  `max(xe, xs+3)`) draws 370.42..373.42 = 1.43 days vs the screenshot's 4 px ≈ 1.2 days. (ii) 2.11 pt (1 day).
- Population (MPXJ on the operator's file, `op_splits.txt` → `op_split_widths.txt`, awk): of the 34 split tasks, 8 have
  at least one segment that is 0 days wide under (i) — 3948, 4616, 4617, 6997, and the complete many-gap bars 621 (326 of
  326 segments), 5767 (46/47), 5766 (5/5), 732 (6/6); 6 have a gap that is 0 DAYS wide at day resolution (7376, 7378 —
  MPXJ splits on the same day, 2025-02-10 17:00 / 08:00 — and 621, 5767, 5766, 732): those gaps cannot be drawn under ANY
  whole-day convention. The minimum-gap ruling the design names is owed for real, not only for 621.
- A gap shorter than a drawable width: on this slide the narrowest drawable gap is 5543's (1 working day + weekend):
  8.41 pt under (i), 6.30 pt under (ii) — visible. The 0-day gaps above draw nothing either way.
- Done point exactly on a segment end (5541, 5540): (i) progress_x = x(2025-01-10) = 517.49 = seg2's drawn end 517.49 →
  R1 shades seg2 WHOLE, as MS Project's line (px 1516 = end of 01-10). (ii) seg2 ends at 519.60, the done point stays
  517.49 → 2.11 pt of seg2 (its last worked day, 01-10) drawn UNSHADED past the done point — contradicts the screenshot.
  The DONE MARK: the head draws it whenever `px < p.x1` (the OUTER bar end, 626.75) as the last 1 pt before px
  (`lodestar_slide.js` finishedPart, `pptx._finished_part`) → under (i) a white 1-pt mark sits ON seg2's last point,
  directly before the dotted gap — MS Project draws no mark there. A rule is owed (ruling 22: "a thin line where done
  ends"); 3948 (Stop 2025-01-03 = its seg3's end) is the same case inside a PINNED population (F3).
- A window that cuts inside a gap — executed at the head (`p56_window.py`, `p56_window.out`):
  ```
  k 98 done point 2025-02-07
  window 2024-12-01 2024-12-31 | today shade_shows: True | R1 shaded days in window: []
  window 2024-11-02 2025-01-05 | today shade_shows: True | R1 shaded days in window: []
  window 2024-12-01 2025-01-20 | today shade_shows: True | R1 shaded days in window: [(2025-01-06, 2025-01-20)]
  window 2025-02-07 2025-06-01 | today shade_shows: False | R1 shaded days in window: [(2025-02-07, 2025-02-07)] (0-wide)
  ```
  Today a window wholly inside 6997's gap gets the legend entry "Shaded: work done through the Stop date" and a span
  clamped across the whole visible width; R1 shows nothing there. `shade_shows` (onepager.py:3315) must become
  segment-aware, and the item itself is still kept (`overlaps` is True) and drawn as a dotted line only.

VERDICT P5: **SURVIVED, conditionally** — R1 reproduces MS Project's broken dark line on all four bars within a day, with
the head's existing 00:00 convention; it is NOT "to the day" unfloored (6997's first shaded run is 0 pt). WHAT THAT
CHANGES: the floor is part of R1, not a painter detail, and the floored one-day segment must be shaded when the done
point lies past it (6997: yes).
VERDICT P6: **SURVIVED for convention (i) with a one-day floor; FELL for convention (ii).** (i) keeps the done point on
seg2's end for 5541/5540 and is the bar's own convention (no pinned byte moves for an unsplit bar); (ii) matches segment
ENDS better (≤ 0.1 day) but puts the done point a day inside seg2 — and the design's candidate in P6 is (i), so the
design stands. OWED beyond the design's text: (1) the floor rule names 8 of 34 tasks, (2) 6 of 34 tasks have gaps no
whole-day convention can draw (same-day splits: 7376, 7378) — the minimum-gap ruling must say what those draw, (3) the
done-mark-on-a-segment-end rule (5541, 5540, 3948).

---------------------------------------------------------------------------------------------------------------------

## P7 — the record: 13 cells refused by name at the head, format 4 refused by 2.4.0, a 13th behind a blank 12th survives
Probe `p7_record.py` (synthetic plan of `test_session_payload_done_part._stopped_timeline`: UID 2 Build, done part 0.5;
H2/H4 through the program's OWN Excel export with `sp._values_row` wrapped, restored through `actions.restore_export`).
HEAD (`p7_head.out`):
```
rows as written: [12, 12, 11, 11]
H1 JSON 13 cells (12th = '0.5'): a values row of the record's list schedule is wider than twelve cells
H3 JSON unknown key 'segments': RESTORED … 4 item(s) …  (items with no segments: silently)
H blank12 xlsx: header cells 12 | UID 2 row read back: 13 cells, last two ['', '2026-03-03/2026-03-03;2026-03-05/2026-03-05']
H blank12 xlsx door: Nothing restored from x.xlsx: a values row of the record's list schedule is wider than twelve cells.
H fourteen xlsx: UID 2 row read back: 13 cells (the 14th cut by RESTORE_COLUMNS = 13)
H fourteen xlsx door: Nothing restored … wider than twelve cells. | JSON door: … wider than twelve cells
```
RELEASED 2.4.0 (`git show origin/main:lodestar/LODESTAR.pyz`, sha256 5dd622eb… = test_record_2_2's 2.4.0 pin;
`python -I p7_rel240.py`, `p7_rel240.out`):
```
2.4.0 FORMATS (1, 2) VALUES_WIDTH None
parse_payload REFUSED: the record is format 4; this program reads formats 1 and 2
```
BUILD SIM (copy, variant v3: VALUES_WIDTH 13, heading "Segments", a PROBE reader unpacking a 13th cell; `p7_sim.out`):
```
H1 JSON 13 cells: RESTORED
H blank12 xlsx: header cells 13 | UID 2 row read back: 13 cells, last two ['', '2026-03-03/…;2026-03-05/…']
H blank12 xlsx door: RESTORED | UID 2 done_part None, segments ((2026-03-03, 2026-03-03), (2026-03-05, 2026-03-05))
H fourteen xlsx door: RESTORED | UID 2 done_part 0.5, segments (…)   <- the 14th cell 'X' silently dropped
H fourteen JSON door: a values row of the record's list schedule is wider than twelve cells
```
VERDICT P7: **SURVIVED** for every named claim: a 13th cell is refused BY NAME at the head (JSON and Excel doors; the
Excel door keeps a blank 12th positionally — the writer writes the empty cell and `read_xlsx_numbered` keeps columns), the
released 2.4.0 refuses format 4 BY NAME, and a blank 12th + filled 13th survives `_sheet_rows`' trailing-blank trim (a
real case: MPXJ splits two 0 % tasks on the operator's file, 7262 and 7265). A new unknown key is restored SILENTLY by
the head (M4's measurement re-made) — so the key route stays rejected.
NEW FALSE PREMISE (not in the design's list): "a longer row is refused by name" holds on the Excel door only while
VALUES_WIDTH < RESTORE_COLUMNS. `web/onepager_actions.py:125 RESTORE_COLUMNS = 13` ("the links sheet is the widest,
13") — with VALUES_WIDTH 13 a 14-cell values row arriving by Excel is cut to 13 and RESTORED with the 14th cell lost,
while the JSON doors refuse it. WHAT IT CHANGES: A3/B3 must raise RESTORE_COLUMNS to 14 (and its comment) in the same
edit, and the inverted refusal test (test_session_payload_done_part.py:267 → "14 refused") must run through the EXCEL
door too, or it cannot see this.

---------------------------------------------------------------------------------------------------------------------

## P15 — "Compare withholding is reachable from the item alone … with no record change"
Read: `from_current` (onepager_compare.py:828-851) and the matched-row constructor (896-922) read the CURRENT
`OnePagerItem`; `current_shade` (1606-1614) reads only the CompareRow; `schedule_from_record` (session_payload.py:477)
rebuilds each slot's `OnePagerDoc` and Compare is recomputed from the restored items. Probe `p15_compare.py` on the copy
with variant v3 (item `segments`; 13th cell written/read; `CompareRow.current_segments` from the current item; a PROBE
"withhold when > 1 segment" in current_shade — a reachability rule, not the build's), on `_stopped_pair()` with the
CURRENT UID 2 given two segments (`p15_sim.out`):
```
LIVE:               {'2': (((2026-03-03, 2026-03-03), (2026-03-05, 2026-03-05)), None)}
RESTORED via pptx:  {'2': ((…same…), None)}
RESTORED via pdf:   {'2': ((…same…), None)}
RESTORED via xlsx:  {'2': ((…same…), None)}
RESTORED with no 13th cell (JSON): {'2': ((), 0.5)}
```
VERDICT P15: **SURVIVED as a mechanism; its wording is false.** Item → CompareRow → current_shade needs no
Compare-specific record field, and all three doors give the live decision back. But it holds ONLY because B3's 13th cell
is written on the CURRENT list's values rows: the control (the same record without it) restores a bar SHADED at 0.5 where
the live slide withheld. So "no record change" means "no change beyond B3's": Option B's Compare-withholds rule cannot
ship before (or without) B3, and the record carries segments for BOTH lists (the writer is shared), so a PRIOR list's
segments travel though no 2.5.0 slide draws them — a LAW 1 sentence owed beside the done part's (session_payload.py:97-101).

---------------------------------------------------------------------------------------------------------------------

## OTHER PREMISES FOUND FALSE (not in the design's list)
1. "VALUES_HEADERS + one heading" is byte-neutral for unsplit schedules — FALSE (P4 v2c: every schedule workbook moves).
2. "A longer values row is refused by name on every door" survives VALUES_WIDTH 13 — FALSE on the Excel door
   (RESTORE_COLUMNS 13 cuts the 14th silently; P7 sim).
3. "One-day segments are an edge case of 6997" — FALSE: 8 of the operator file's 34 split tasks have a 0-day segment
   under the bar's convention, and 3948 (one of them, also with its done point on a segment end) is in a PINNED population
   (F3 Honeycutt).
4. "A minimum-gap rule is owed only for many-gap bars (621)" — FALSE: 7376 and 7378 (79 % / 84 %, in progress) are split
   by MPXJ on ONE day (2025-02-10 17:00 → 08:00): no whole-day drawing can show their gap. (PA1 also found the design's
   reader rule misses exactly these two.)
5. UNVERIFIED, not probed: other tests load real files that hold split tasks and may pin geometry or bytes not named by
   the design — test_onepager_deck_layout.py:755 (LTF2, LP11), test_onepager_progress_layout.py (LTF2, SSI pair),
   test_onepager_page_space.py:1008 (Large_Test_File_Leveled), tests/lodestar/test_lodestar_schedule_page.py /
   _actions.py (SSI pair). PA1 measured 120 MPXJ split tasks on LTF2. A builder must read these before B1/B2.

## FILES
probes/PA3: p4_f3_population.py(.out), patch_v1.py, variant.py, run_pins.sh, run_variants.sh, pins_v1.log,
hcensus_v1.log, pins_variants.log, p4_f3_ident.py, f3_v1.txt, f3_v2c.txt, p56_hand.sh(.out), p56_window.py(.out),
op_splits.txt, op_split_widths.txt, p7_record.py, p7_head.out, p7_sim.out, p7_rel240.py(.out), rel240/LODESTAR.pyz,
p15_compare.py, p15_sim.out, cp/ (scratch copy, left at variant v1).
