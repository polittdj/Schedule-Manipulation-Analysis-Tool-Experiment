# Brief P1b — the split: `split_slides`, `build_slides`, links across slides, continued swimlanes, whole-list colours (PLAN 10; P1 SPLIT by [P10B-09])

Your id: `P1b`. Group G2 with S (no shared file); after G1 (P1a) is carried in. Read `$B/plan10/briefs/_COMMON-10.txt` (part of this
brief) WHOLE first. Design: `$B/plan10/PLAN-10.md` b.3, b.4, b.5, (d). Never end your turn on a run.

## You OWN
`src/schedule_forensics/reports/onepager.py`; NEW `tests/reports/test_onepager_slides.py`.

## IN (anchors by name: P1a's `READABLE`, `paged`, `CONTINUED`, `slide_subtitle`, `slides_note`, `OTHER_SLIDE_REASON`; `build_layout`
## (`scene` — today it takes a GLOBAL PREFIX `all_items[:k]`, then risks `all_risks[: max(0, k - len(all_items))]`, READ — `pack`, `draw`),
## `Lane` (`name`, `lines`, `index`, `color`), `LANE_COLORS`, the legend chips (`("lane", name, li % LANE_COLORS)`), `_logic`,
## `link_notes`, `subtitle_for`, `frame_lanes`)
1. QC-3 FIRST: grep every use of `Lane.index`, `Lane.color`, `Placed.lane` and `lay.lanes[...]` in `src/` (Python AND
   `web/static/*.js`): is `Lane.index` ever used as a POSITION in `lay.lanes`? Write the answer in your notes before item 4.
2. `split_slides(units, fits) -> list[list[row]]` — GENERIC (P2 calls it with its own trial; REVISED [P10B-08]): `units` = the swimlanes
   in first-seen order, each its rows in sheet order then its own risks (a risk rides on the slide holding its lane's LAST row —
   REVISED [P10T-03]); `fits(rows) -> bool` = the caller's one-slide trial (`build_layout(..., paged=True)` leaves nothing off).
   THE RULE (REVISED [P10T-04]; NUMBERS — the lead's model checks this): FEWEST slides by filling each slide to the bottom in that order;
   and when cutting ONLY between whole swimlanes gives the SAME count, cut only there (`SPLIT_KEEPS_LANES_WHOLE = "free"`; `"always"` =
   whole swimlanes whatever the count — built and tested, not the default). A lane taller than a slide continues; a slide always draws ≥
   1 row (a row that cannot fit alone is drawn forced, as `frame_lanes(force=True)` does, and that slide's notes say so — never a loop,
   never an empty slide). The attack's stand-in counts to reproduce (`$B/scratch/P10-truth/probes/p_greedy.py`, run on the r28
   prototype): lanes `[30,30,30,30]` → whole-lane 4, fill 3 → the rule gives 3; `[40,40,40]` → 3 and 3 → whole lanes; `[10]*12` → 3, whole lanes.
3. `build_slides(items, today, title, subtitle="", *, <build_layout's keywords>, risks=...) -> tuple[Layout, ...]`: one `build_layout(...,
   paged=True)` per slide on that slide's rows, with the WHOLE list's timescale and window (`lo/hi` from all items) and today line;
   subtitle + `slide_subtitle(...)` only when n > 1, the subtitle's counts the WHOLE list's (`subtitle_for`'s items, milestones,
   activities AND swimlanes, risks) — LEAD default, PLAN-10 b.4; `slides_note` in slide 1's `notes` when n > 1. One slide ⇒ exactly
   `(build_layout(..., paged=True),)`, equal (`==`) to `build_layout(...)` (unpaged) for a list that fits.
4. A continued swimlane: `Lane.name` stays the PLAIN name; `CONTINUED` is appended where the NAME IS WRAPPED into `Lane.lines` (the trial
   measures it) — REVISED [P10T-06]. `Lane.index`, `Lane.color` and the legend chips' colours = the swimlane's first-seen index in the
   WHOLE list (a keyword your per-slide build takes; unpaged: unchanged) — REVISED [P10B-05].
5. Links (`_logic`): an end on another slide → no `PlacedLink`; `link_notes` names it with `OTHER_SLIDE_REASON` and the other end's slide
   number. LAW 1 — the lead's model checks this (both ends are drawn rows).
6. Measure the split's cost on 2,000 rows in 40 lanes (two trials per cut under the "free" rule): seconds, in your return.

## OUT
The web seam and the census (P1c); Compare (P2); exporters; the oracle module (your own test judges with typed rules).

## Red first (`test_onepager_slides.py`)
- Union: the multiset of the slides' `Placed.key`s AND risk keys is the input's exactly, for 60, 180 and 2,000 rows, risks in two lanes
  that are not the last. MUTANT (scratch copy): slide 1 built from its rows minus the last → the test names the missing key; a second:
  risks dropped from the split → named.
- The rule: the six lane shapes above give the counts above under "free", and under "always" the attack's whole-lane counts (`[30,30,30,30]` → 4, `[20,45,20,45]` → 4, `[58,2,58,2]` → 4); a 130-row single
  lane → 3 slides, `lines` of slides 2-3 end `CONTINUED`, every slide's `Lane.name` == the plain name.
- Every slide: `label_pt >= 5.0`, `row_h >= 7.0`, `left_off == ()`; the same `t0, t1, x0, x1, today_x`; lane C has the same `color`
  and `index` on every slide as in the whole list (`$B/scratch/P10-build/probes/lane_colour.py` printed `whole ('C',2,2)`, `alone ('C',0,0)`).
- A link between rows on slides 1 and 2: no arrow; both slides' `link_notes` say it with the other slide's number.
- One slide that fits: `build_slides(...)[0] == build_layout(...)` for the 4-row list of `tests/reports/test_record_2_2.py`.
- THE SWITCH: P1a's eight files green UNCHANGED. Tripwire: `tests/reports/test_record_2_2.py`.

## Gate
Your files; `test_record_2_2.py`; P1a's eight files; ruff, format, mypy, bandit; the 3.10 probe (`build_slides` on 180 rows). REBUILD NEEDED.
