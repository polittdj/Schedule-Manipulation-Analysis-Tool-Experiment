# REVISION-D2 — the attacks `truth` (D2T-01..06) and `build` (D2B-01..08) on the stage-D2 plan, ruled

Reviser `D2-revise`, 2026-12-05 from 12:46Z (`date -u`). Model: NOT the lead's — the lead re-runs every line before use.
Every finding was re-run on the reviser's OWN copies: `S=$B/scratch/D2-revise`, `t` = `git -C $M archive 254ea1f9 src tests tools
pyproject.toml lodestar docs/STATE/lodestar-2.4-build`, `proto` = `cp -r $B/scratch/D2-plan/proto` (imports proven:
`…/D2-revise/t/src/schedule_forensics/__init__.py`, `…/D2-revise/proto/src/…`; `diff -rq` t vs proto: `onepager.py`,
`onepager_compare.py`, `web/onepager.py` only). Probes copied to `$S/probes/`; each run is `cd $S/<tree>; PYTHONPATH=$S/<tree>/src
python -u $S/probes/<probe>.py [args]`. Notes: `$B/notes/D2-revise.md`.

COUNTS: ACCEPTED 13 · ACCEPTED IN PART 1 (D2T-05) · REFUTED 0.

| finding | ruling | what changed (plan § / brief) | evidence (tree: probe → the line it printed) |
|---|---|---|---|
| D2T-01 legend "Shaded" with nothing shaded | ACCEPTED | plan b.2 "ONE COMPUTATION", b.5, (d), (e) row 15; D2a items 3, 7 + test; D2b rule + case + mutant | proto `p_timeline.py` → `P1 item 1 x0..x1 112.0 310.96 progress None progress_x None` / `P1 legend kinds ['activity', 'milestone', 'done', 'progress', 'today', 'lane']` |
| D2T-02 the tone is nearly invisible against its bar | ACCEPTED — the remedy is the done MARK; the alternative "a separation floor" is REFUTED as infeasible | plan b.3 "THE DONE MARK", b.7, (d), (e) row 17; common block; D2a (none), D2b glyph `done-mark`, D2t mark test, D2c 2a, D2p 1a + renders; O1 | t `p_sep.py` → `pairs 80 below 1.5:1 49 at/above 3:1 0`, `LOW lodestar:contrast hue 5 5BFF9E tone 94FFC0 sep 1.07`; t `r_feasible.py` (mine) → `rows 80 with a tone at sep>=3 AND inside ink>=4.5: 35`, `MARK polaris:daylight min inside-ink vs hue|tone 4.78` (every other view higher) |
| D2T-03 `progress` 150 reaches the slide | ACCEPTED (layout clamp); the restore's range check is OUT of D2's files → L5 | plan b.2; D2a item 3 + test; D2b mutant | proto `p_timeline.py` → `P14 progress 150.0 progress_x 434.065 x1 434.065 done True`; proto `p_restore.py` → `tampered restore: accepted` / `tampered items [('1', 150.0, True), …]` |
| D2T-04 a 1000-character name leaves the slide | ACCEPTED | plan b.5 "A LONG NAME", (d), (e) row 13; D2a item 7 + test `[200\|255\|1000]`; D2b cases; L3 | proto `p_longname.py 1000` → `legend slack x 108.0 w 1070.5 right 1178.5`; proto `p_longname_r.py 1000` (mine: + the oracle) → `legend_pt 2.0 faults [Fault(kind='off_slide', where='legend:8', …)]`; `onepager.py:1515` `W, H = 960.0, 540.0` |
| D2T-05 two day lengths: the slide does not say why there is no "was" | ACCEPTED IN PART: the sentence goes into the Compare LAYOUT's notes (the page shows it beside the slide); the slide FACE has no notes area and gets none | plan b.6; D2a item 9 + test; Q5 | proto `p_slack_cases.py` → `TWODAYS slide notes [] day note Driving slack change not computed: …`; READ `lodestar_studio.py` `assumed = lay_notes + tuple(cdoc.notes)` (layout notes → the page's "Read with an assumption"); READ `onepager_compare.py` `Table("Notes", …, slack_day_note(doc) …)` (the Excel export already says it) |
| D2T-06 the shading is calendar-linear | ACCEPTED (note) — no design change; the words say "approximate" | plan b.2, (g); O1 | proto `p_timeline.py` → `P2 pt/day 26.8387 progress_x in days after 3/2 5.5 today in days after 3/2 7.0` |
| D2B-01 a clipped span's DOM box is the unclipped box (BLOCKING) | ACCEPTED | plan (d) "THE CLIP IS JUDGED…", (e) row 18; common block; D2p test rewritten (attributes + pixels), mutant | t `clipbox.py $S/t` (Chromium) → `bar getBBox [10, 100] gBCR [18, 100]`, `span getBBox [10, 100] gBCR [18, 100]`, `unclipped getBBox [10, 100] gBCR [18, 100]` |
| D2B-02 "every row unchanged" is false for the target | ACCEPTED | plan (e) row 14; D2a test rewritten + 4th mutant (`_status` reads slack) | t `slack_alone.py` → `row 1 unchanged finish 2026-03-02 -> 2026-03-02 slack 1.00 -> 2.00` … `row 4 slipped finish 2026-03-06 -> 2026-03-09 slack 0.00 -> 0.00`; READ `_status(start_delta, finish_delta)` |
| D2B-03 a tspan's class is never a role; `unplaced` is silent | ACCEPTED | plan b.7a, (c), (d); common names; D2b item 3 (no role + a proving test), D2p, D2e assert `painted.problems == []` | t `unplaced.py` → `unplaced on a painter that drew nothing: []`, `dom_scene problems: 24 ["in the model, never painted: ('caption', 0) 'DATA DATE 1/7/26'", …]`; READ `page_space_painters.SVG_TEXTS` (`querySelectorAll('text')`), `unplaced` (`if got is None: continue`), `dom_scene` (`t["text"] != box.text`) |
| D2B-04 "half-up" vs Python `round` | ACCEPTED | plan b.7 "ROUNDING, EXACT"; common tone rule `(13*v + 7*pole + 10) // 20`; D2t names the four + mutant; D2c | t `tone_round.py` → `channels 240, disagreements 4`: `lodestar:dark hue 1 channel 2 value 205.0 pole 255: round 222 floor+.5 223 exact 223`, `lodestar:bright hue 3 … round 248 … 249`, `lodestar:print hue 3 … 248 … 249`, `polaris:apollo hue 7 channel 1 … round 170 … 171`; no `export:print` line |
| D2B-05 every legend entry shrinks with the name | ACCEPTED (merged with D2T-04; the fallback keeps the legend ≥ 5.0 pt for this entry) | as D2T-04; L3 | proto `longname.py` → `name 255: … legend_pt 5.0 … faults []`, `name 400: … legend_pt 3.9417…`; proto `longname_r.py` → `name 600: … legend_pt 2.6937…`; READ `LEGEND_SIZES = (6.5, 5.75, 5.0)` (`onepager.py:1668`), `legend_zone` `max(2.0, …)` |
| D2B-06 the reveal shows the span before its bar | ACCEPTED (note) | plan b.3 "THE SPAN IN THE REVEAL"; D2p item 1 + test | READ `lodestar_studio.css:439` `.lss.is-reveal .lss-glyph{animation:ls-grow .55s …}`; `lodestar_slide.js:298-301` `var origin = "transform-origin:" + p.x0 + "px " + p.y + "px;--d:" …` on the bar |
| D2B-07 spans cannot be counted in LibreOffice's PDF; `_Page.shape` has no clip | ACCEPTED (note) | plan b.3 "PDF CLIP", (d); D2c item 2 + tests; D2e item 2 | READ `pdf.py` `_Page._mark`: `self.ops.append(b"% " + name…)`; `_Page.shape` (no ` W ` clip) |
| D2B-08 `assert` in `src` | ACCEPTED (note) | common block; D2a item 7 | proto `bandit -q -r src/schedule_forensics/reports/onepager_compare.py` → `[B101:assert_used] … onepager_compare.py:1408:4`, exit `1`; t: exit `0` |

SHARED-FILE CHECK (after the edits): the "You OWN" block of each brief, file names extracted (`awk '/^## You OWN/…' | grep -o
'….(py|css|js|pyz)'`) → 32 entries, `uniq -d` → none (no file owned twice in the whole stage, so none within a group).
KEPT OUT: ruling 16, stage E, stage F. Every "NUMBERS" and "LAW 1" mark kept (plan: 9 and 9 occurrences after the edits).

## What the lead must decide (each with my default; the briefs build the default)
- L2 [D2T-02] the done MARK — a one-point band in the bar's own inside ink where the finished part ends (only when it ends inside
  the drawn bar). Default YES. Without it the finished part differs from its bar by 1.07–1.45:1 in the dark views.
- L3 [D2T-04, D2B-05] a target name too long for one legend row at 5.0 pt reads "Unique ID N" in the legend (the row still says
  "(target)"). Default YES — a narrow departure from G49's "by its name while drawn"; the alternative is a legend at 2 pt that leaves
  the slide.
- L4 [D2T-03] `Placed.progress` = the clamped percent. Default YES.
- L5 [D2T-03] the restore accepts a percent cell of "150" (`session_payload._values_of`: an isfinite check only) — no D2 sub-stage
  owns that file. Default: a separate item after D2 (the slide clamps; the extra field "% Complete", if selected, still shows the
  record's "150%").
- Q5 (revised) [D2T-05] the day-length sentence goes to the layout's notes (the page), not onto the slide face. Default YES.
- Q1–Q4, Q6–Q8 as the plan's (h) (unchanged by the attacks).

## WHAT THE OPERATOR MUST ANSWER
O1. When a task is partly done, the slide shades the finished part of its bar. How should that look?
- A (recommended): the finished part is a lighter shade of the bar's colour on screen (in the PowerPoint and PDF, a darker shade for
  the darker colours), with a thin line in the text colour where the finished part ends. Every date written inside a bar stays
  readable, and the line shows where "done" stops even on the dark screen views, where the two shades are very close. The shading
  counts calendar days, so across a weekend it is approximate (half done on a two-week task ends mid-weekend, not on Friday).
- B: the same shading without the line. Cleaner, but on the dark screen views the finished part is hard to tell from the rest.
- C: no shading — a thin dark line through the middle of the bar from its start to the % complete, like MS Project's progress line.
Default: A.
O2. Picking extra fields makes each task's label longer, for example "Pour footings · Stage S1 · Owner Bob". With many long fields
fewer tasks fit on the slide. What should give way?
- A (recommended): the tasks that do not fit are left off and listed by name under the slide, as today; every label keeps all its
  fields.
- B: a task first loses its extra fields, and only then is a task left off — so more tasks fit, but some labels show their fields and
  some do not.
Default: A.

## Still UNVERIFIED after the revision
Every painter's drawing of the span, the mark and the run (no render by the planner, the attackers or me — D2p renders); whether a
date or name crossing the mark stays readable; whether one screenshot pixel pair per view is stable (D2p measures); the
Compare-window case of D2T-01 (only the Timeline ran; one computation covers both by construction — D2a and D2b test both); the
long-name rule's exact switch point on real fonts (the width test is the layout's own); MS Project's 255-character limit; the
whole regression set on any revised prototype (no prototype of the revision was built — the lead's regression set per group decides);
`onepager.js` / `onepager_compare.js` (not read by me); the released 2.2.x/2.4.0 archives reading `Done mark:` shapes (stage E).
