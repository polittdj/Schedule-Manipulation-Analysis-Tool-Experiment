# REVISION 10 — the rulings on the two attacks of PLAN 10 (`truth`, `build`), and what the lead and the operator must answer

Reviser `P10-revise`, 2026-12-06 from 00:51Z (`date -u`). Model: NOT the lead's — every line below carries the command that printed it;
the lead re-runs before use. B = `/tmp/claude-0/s/422178489013/scratchpad/build`, S = `$B/scratch/P10-revise`. Tree judged: `2ba98ec3`
as `$S/tree` (`git archive`; import proven → `…/P10-revise/tree/src/schedule_forensics/__init__.py`); the main tree's head `36466642` =
`2ba98ec3` + two planning documents (`git diff --stat 2ba98ec3 HEAD` → 2 files under `docs/…/session8/`). The attacks' own copies and
the planner's `r28` prototype were RUN, never edited (`PYTHONDONTWRITEBYTECODE=1`). Nothing of the repository was edited; no git write;
one process at a time; nothing left running. Notes: `$B/notes/P10-revise.md`. The plan and the briefs were rewritten IN PLACE
(`$B/plan10/PLAN-10.md`, `$B/plan10/briefs/`); the planner's plan is kept as `$S/PLAN-10.orig.md`.

COUNTS: 18 findings — ACCEPTED 17, ACCEPTED IN PART 1, REFUTED 0. (The truth attack named its 7th finding "P10B-01", which collides with
the build attack's first; here it is **T-07**.)

## THE RULINGS

| finding | ruling | what changed | my evidence (command → the line it printed) |
|---|---|---|---|
| T-01 the finished part placed by the date alone | ACCEPTED — and carried further: the slide draws a FRACTION | b.2: `done_through` is an INSTANT; NEW `done_part` = `(done_through − Start)/(Finish − Start)`, 6 places, ≤ 0 → none, 100 % → 1.0; `OnePagerItem.done_part` (P1a), the record's 12th cell "Done part" (S), `progress_x = a + done_part·(b − a)` (D2a1/D2a2), the oracle (D2b'); W, S, D2a1, D2a2, D2b', _COMMON rewritten; LEAD Q8, Q10 | `PYTHONPATH=$PWD/src python -u ../../P10-truth/probes/r24_false.py $PWD` (in `$S/tree`) → `UID 2 [10-day task 90 %, Stop 13:00 on its last day] … shaded fraction of bar 1.0`, `UID 3 [5-day task 20 %, Stop 17:00 on its first day] … None`. Mine, `$S/probes/p_frac.py $PWD hand` → `UID 2 pct 90.0 frac 0.9853`, `UID 3 pct 20.0 frac 0.0857`; on `Large Test File` → `{'in-progress task': 108}` with no `Stop <= Start` and no `Stop >= Finish` key printed, `UID 6997 … frac 0.7376`, `UID 4593 … pct 1.0 frac 0.0026`. WHY a fraction: `OnePagerItem.start/finish` are `dt.date` (READ) and the bar is `x_of(start date) … max(x_of(finish date), a+3)`, so the record must carry what the slide draws |
| T-02 some Stop dates after the status date | ACCEPTED (a note) | b.2 says it; D2b': shading past the today line is no fault | `r24_census.py ltf1.xml` → `'task: Stop AFTER the status date': 3`, `aftersd [5505, 4616, 1489]`, status `2025-02-07 17:00:00`; ltf2 → `aftersd []` |
| T-03 risks have no place in the split | ACCEPTED | b.3: a risk rides with its lane, on the slide of the lane's LAST row; the union rule counts risk keys; P1b, P2, P4o; LEAD Q11 | in `$B/scratch/D3-plan/r28`: `python -u ../../P10-truth/probes/p_risk.py` → `risk placed key R1 lane index 0 y 282.2`, `risk in left_off: ['risk: Lane A · Risk one (2/3/27, row 2)']` |
| T-04 whole-lane splitting uses more slides | ACCEPTED | b.3's rule: FEWEST slides, cut only between whole lanes when that costs no slide (`SPLIT_KEEPS_LANES_WHOLE = "free"`, `"always"` built too); QC-3 row 16 REFUTED; O2 reworded; LEAD Q3 | in r28: `p_greedy.py` → `lanes [30, 30, 30, 30] … A(by lane) 4 slides … B(fill) 3 slides`; `[20, 45, 20, 45] … 4 … 3`; `[58, 2, 58, 2] … 4 … 3`; `[40, 40, 40] … 3 … 3` |
| T-05 LAW 1: the date leaves where nothing shows it | ACCEPTED IN PART: the plan's sentence was FALSE and is corrected; the default (it travels, like `Percent complete`) is the LEAD's to keep or narrow | b.2 LAW 1 paragraph rewritten; S says it; LEAD Q6 reworded; as a fraction no calendar date leaves | READ `$S/tree/src/schedule_forensics/reports/session_payload.py`: `for slot, doc in (("prior", st.onepager_prior), ("current", st.onepager_current)):` and in `_list_record` `rec["values"] = [_values_row(it, keys) for it in doc.items]` |
| T-06 "(continued)" in the lane NAME reaches the alt text | ACCEPTED, with a different fix: the suffix lives in `Lane.lines` only (no new Layout field, no digest moves) | b.3, _COMMON, P1b, P2, P3 (alt text plain), P4o (`slide_order`), P5 (a record-less restore gives ONE lane); LEAD Q12 | READ: `pptx.py` `_item_descr(` … `lane=lay.lanes[p.lane].name,`; every painter draws `lines`: `pptx.py:1283 s.text(…, lane.lines, …, name=f"Lane name: {lane.name}")`, `pdf.py:846 lane.lines,`, `lodestar_slide.js:251 ln.lines.forEach`; `layout_json` is `asdict(layout)` (a Lane field WOULD move the digests). Not executed |
| T-07 the eleven POLARIS² files are not the switch's tripwire | ACCEPTED | _COMMON "THE SWITCH", (f), HOW TO RUN: the tripwire is the 41 `tests/reports` tests (in the regression set); the eleven stay as POLARIS²'s own regression | in r28: `pytest tests/reports/test_record_2_2.py $(ls tests/web/test_onepager_*.py \| grep -v browser) -q -p no:cacheprovider` → `240 passed in 43.08s` |
| T-08 POLARIS² without the switch | ACCEPTED (evidence for LEAD Q1 / O4) | b.10 quotes it | NOT re-run by me (the attack's `p_polaris.py`: `drawn 57 left_off 73 … label_pt 5.00` and "does not fit one slide even at the smallest size") — UNVERIFIED by P10-revise |
| B-01 the switch-on reds a file another sub-stage owns | ACCEPTED | ONLY P5 turns `onepager_paged` on and OWNS every LODESTAR left-off test file (8 + `test_deck_fallback_schedule.py`); its first step forces the switch in a scratch copy and lists what goes red | build's mutant `$B/scratch/P10-build/m5` (`_left_off_notes` → `[]`): `pytest tests/lodestar/test_lodestar_schedule_words.py -k "left_off_sentences or leaves_tasks_off"` → `2 failed, 2 passed, 106 deselected in 19.99s`; `grep -rlE "left_off\|left off\|LEFT_OFF\|rows left\|leaves_tasks_off" tests/lodestar tests/reports/test_deck_fallback_schedule.py` → the 9 files |
| B-02 the page change reds P5's file | ACCEPTED — the same observable as switching on, so these pins are P5's (G5), and P6a owns the file after | P5, P6a | `m6` (`if True:` in `_left_off_notices`): `pytest tests/lodestar/test_lodestar_surface_uid.py -k left_off` → `2 failed, 1 passed, 23 deselected in 2.60s` (`…[timeline]`, `…[compare]`); `$S/tree` → `3 passed, 23 deselected in 2.60s` |
| B-03 print of n slides is a redesign | ACCEPTED (by READ; the render NOT re-run) | b.8 PRINT; NEW sub-stage P6c owns `lodestar_studio.css` and the print / full-screen pins (re-pinned BY NAME) | READ `lodestar_studio.css` `@media print`: `body.ls-app .ls-root{position:fixed;inset:0;height:auto;overflow:hidden}`, `.ls-print-zone{position:fixed;inset:0;…}`; `test_lodestar_studio_browser.py:753 def test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets` adding `.ls-root{position:static!important}` |
| B-04 the script binds one host; "drawn" reads slide 1 | ACCEPTED | b.8; P6a (`drawn` from every slide), P6b (every handler, scrub, preview, full screen on every host) | `grep -n lsSlide lodestar_studio.js` → `271: var host = $("lsSlide");`, `340: … closest("#lsSlide svg")`, `349: D.querySelector("#lsSlide svg")`, `363: …`; `lodestar_studio.py:1822 drawn = {(d.pred, d.succ, d.kind) for d in (model.layout.links …)}` |
| B-05 a lane's colour is per slide | ACCEPTED | b.4; P1b (whole-list `index`/`color`/chips), P2, P4o `slide_colour` | `lane_colour.py` (in `$S/tree`) → `whole list: [('A', 0, 0), ('B', 1, 1), ('C', 2, 2), ('D', 3, 3)]`, `subset C,D laid out alone …: [('C', 0, 0), ('D', 1, 1)]`; painters read `lane.color` (`pptx.py:1449`) and `ln.index` (`lodestar_slide.js:55`) |
| B-06 the oracle's independent bound is false for long lane names | ACCEPTED | (d) `slide_minimal`: the bound only for the measured shape | `bound54.py` → `short lanes, short tasks: n=54 lanes=6 row_h 7.06 label 5.00 … True`; `long lane names: n=54 lanes=6 row_h 6.93 label 4.60 … False` |
| B-07 the web seam is never judged | ACCEPTED | P4o lays the population out through `onepager_slides` / `onepager_compare_slides` with the attribute set on the instance; P5 asserts the union on LODESTAR's own decks | READ: `grep -n "__slots__" web/state.py` → none; `class SessionState` at `web/state.py:480` |
| B-08 P2 has no splitter to call | ACCEPTED | P1b delivers `split_slides(units, fits)`; P2 calls it with its own trial | READ `onepager.py` `scene()`: `shown = all_items[: min(k, len(all_items))]`, `risks_in = all_risks[: max(0, k - len(all_items))]` |
| B-09 three sub-stages too big | ACCEPTED | P1 → P1a/P1b/P1c, D2a' → D2a1/D2a2 (split by FILE so the halves can run beside others), P6 → P6a/P6b/P6c; 19 sub-stages in 9 groups; ownership re-checked | a script over every brief's `## You OWN` block (full paths and basenames) → `G1 … G9 SHARED(basename): none` |
| B-10 loose ends | ACCEPTED, each | DEMOS (not TOUR) line → P6a; `<Slides>n</Slides>` → P3; `_from_shapes` + its pins → P5; the subtitle's counts → whole list (LEAD Q9); "risks last" → T-03; `[compare]` pin → P5's scratch-copy census | `grep -n "items left off are named" lodestar_studio.py` → `153: ("window", …)` with `DEMOS` at 149 and `TOUR` at 2617; `pptx.py:414 …<Slides>1</Slides>…`; `onepager_actions.py:613 held = "outside its window, or past what one slide holds"`; `test_deck_fallback_schedule.py:384 _TASKS_OFF = …`; `subtitle_for(doc, layout_lanes, …)` at `reports/onepager.py:3939` |

WHAT FELL IN THE PLAN (QC-3, recorded in PLAN-10 (e) rows 16-22): the lane-greedy split (row 16), placing by a date (17), "risks last"
(18), "the cell is on the slide's face" (19), the eleven files as tripwire (20), one colour per lane by construction (21), the alt text
surviving a continued name (22). WHAT HELD (the attacks tried and could not break it; re-run by me where marked): a 12th trailing field
on `OnePagerItem` leaves `test_record_2_2` green (truth: `22 passed`, NOT re-run by me, no red twin); the subtitle suffix keeps 59 rows
(truth, NOT re-run); a 3-slide deck by P3's recipe opens in LibreOffice (`Pages: 3`) and both released readers restore all 180 rows
(build, NOT re-run); the census of in-progress tasks (re-run: identical).

## WHAT THE LEAD MUST DECIDE (the briefs build each default)
Q1 the `paged` switch, default off; LODESTAR on — YES. Q2 ruling 28 binds task labels; lane names keep 4.5 pt — YES. Q3 (revised) the
split = fewest slides, whole lanes only when free — YES. Q4 legend per slide — YES. Q5 slides stacked; `slides` key only when n > 1 —
YES. Q6 (revised, LAW 1) "Done part" travels for every item of both documents, as `Percent complete` does — YES (alternative: the
"current" slot only). Q7 a lane's change summary shows the whole lane on every slide — YES. Q8 (revised) a Stop at or before the Start
instant draws nothing (0 real cases); a sliver is drawn (UID 4593) — YES. Q9 (new) every slide's subtitle states the WHOLE list's
counts — YES. Q10 (new) the record carries the fraction, not the Stop date — YES. Q11 (new) a risk rides with its lane's last row — YES.
Q12 (new) "(continued)" in the drawn lines only — YES.

## WHAT THE OPERATOR MUST ANSWER (plain words; four questions; our recommendation first)

**1. One bar, checked by eye in MS Project (about two minutes).** This decides where the shaded "done" part of a bar ends.
Open **`Large Test File.mpp`** (in the `00_REFERENCE_INTAKE/mpp` folder — the name with SPACES; `Large_Test_File.mpp` with underscores
is a different file). Gantt Chart view. Find the task with **Unique ID 6997** (Find… → field "Unique ID", "equals", 6997). Its bar runs
from **1 Nov 2024 to 14 Mar 2025** and it is **51 % complete**. Inside the bar there is a thin dark line — MS Project's progress line.
**Where does that thin line end?** (Zoom the timescale to months. If resting the mouse on the thin line opens a small box with a date,
write that date down too.)
- **A (what we build now): about 7 Feb 2025** — the file's own "Stop" date (add the column "Stop" if you like: it should read 2/7/25).
  The slide would shade about three quarters of that bar, up to 7 Feb.
- **B: about 9 Dec 2024** — the start plus the task's "Actual Duration", counted in working days. The slide would shade a little over a
  quarter of the bar, up to 9 Dec. (Choosing B moves the shading on 22 of the 108 in-progress tasks of this file.)
- If the line ends somewhere else — for example about **8 Jan 2025**, halfway along — tell us the date you see.

**2. When a list needs more than one slide, how is it split?**
- **A (recommended): as few slides as possible.** Each slide is filled to the bottom; a swimlane that runs past the bottom carries on
  at the top of the next slide with "(continued)" after its name. Whenever keeping every swimlane whole needs no extra slide, the
  swimlanes are kept whole. The slides look full; now and then a swimlane is broken across two slides.
- **B: a swimlane always stays together** (when it fits on one slide), even when that costs one more slide. Example: four swimlanes of
  30 tasks come out on 3 slides under A and on 4 slides under B. Every swimlane is whole; some slides are partly empty.

**3. On LODESTAR's screen, how are several slides shown?**
- **A (recommended): one under the other** — scroll down to see slide 2, 3, …; each is labelled "Slide 2 of 3"; printing prints one
  sheet per slide.
- **B: one at a time** with "Previous" and "Next" buttons (printing still prints every slide).

**4. POLARIS² (the main tool's One-Pager, frozen today) — does it change too?**
- **A (recommended): it stays exactly as it is** — one slide, small text when crowded, and the tasks that do not fit listed under it.
- **B: it gets the same many-slides rule** — a change to a frozen tool, and more work.

**NOT a question — what your answer "10. B" (ruling 28) changes for an Excel list that 2.4.0 draws on ONE slide today:**
- A list whose text 2.4.0 already draws at 5 pt or larger (roughly up to 59 rows in one swimlane, 54 in six) does NOT change: the same
  slide, the same six exports byte for byte, the same record saved inside them.
- A list 2.4.0 squeezed onto one slide with smaller text (below 5 pt — roughly 60 to 115 rows, or fewer rows with very long names)
  now comes out on **two or more slides** at a readable size. Each slide's subtitle ends "· Slide 1 of 2"; the swimlanes keep their
  colours from slide to slide; each slide's legend lists only what that slide shows.
- The sentences "Dense …" and "Extremely dense …" under the slide disappear. In their place: "This list needs 2 slides at a readable
  size (labels 5.0 pt): every row is drawn once."
- A list where 2.4.0 had to leave rows OFF the slide ("left off the slide, named below") now draws EVERY row; the list of left-off
  rows, the extra PDF pages that listed them and the speaker notes that named them are gone.
- The PowerPoint file holds all the slides; the PDF has one page per slide; the Excel export keeps the same tables (its Notes say how
  many slides). The record saved inside the file is still ONE and still holds every row.
- A link between two rows that land on different slides has no arrow; each slide's notes name it and the other slide.
- Opening a crowded deck made by 2.4.0 in 2.5.0 lays it out again under the new rule, so it too comes back on several slides.

## HOW LONG (the plan's end has the detail)
19 sub-stages in 9 groups. ESTIMATE: about 40 to 80 agent-hours (most likely about 55) and about 14 to 27 hours of wall time — an
estimate from this session's measured groups (44-69 minutes each, the regression set ~26 minutes), not a measurement.

## UNVERIFIED (said, not settled)
The operator's eye on UID 6997 (which of Stop / the walk MS Project's bar ends at); that MS Project's bar is time-linear from Start to
Finish (so its look is the same FRACTION of LODESTAR's bar); a paging prototype of the plan's own `split_slides` / `build_slides`; the
n-slide writer's bytes and n == 1 byte-equality (P3); the print redesign (P6c) — I did not re-render the attack's print probe; a
record-less restore of a deck with a continued lane (P5); whether `Lane.index` is used as a position anywhere (P1b's first step); the
split's cost on 2,000 rows; the attacks' findings I read but did not run: T-06 (by design), T-08, B-03 (render), and the "held" items
above marked NOT re-run; that 2.5.0 lays a crowded 2.4.0 deck out again on several slides when it is opened (the plan's b.8 restore
rule; not run by me).
