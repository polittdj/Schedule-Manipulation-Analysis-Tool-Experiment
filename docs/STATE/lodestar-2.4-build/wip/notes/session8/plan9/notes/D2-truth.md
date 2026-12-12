# D2-truth notes (attack plan D2, lens truth)

Started Sat Dec  5 12:35:49 UTC 2026. Status: reading plan.

## Setup (12:36Z)
- pristine copy: `$S/t` = `git archive 254ea1f9 src tests tools pyproject.toml lodestar docs/STATE/lodestar-2.4-build`; import → `…/D2-truth/t/src/schedule_forensics/__init__.py`
- proto copy: `$S/proto` = cp -r of `$B/scratch/D2-plan/proto`; import → `…/D2-truth/proto/src/…`. diff vs t: onepager.py, onepager_compare.py, web/onepager.py only.
- S=$B/scratch/D2-truth. Probes in $S/probes.

## Findings so far
- F1 (P1) progress legend shows with NO progress_x: `cd $S/proto; PYTHONPATH=$S/proto/src python -u $S/probes/p_timeline.py` →
  `P1 item 1 x0..x1 112.0 310.96 progress None progress_x None` / `P1 legend kinds ['activity', 'milestone', 'done', 'progress', 'today', 'lane']`
  (30% bar 3/2..3/27, window 3/16..4/30). Plan b.5 condition (percent>0 over shown) contradicts oracle (d) `progress_legend: progress_x <=> entry`.
- F2 (P2) calendar-linear: 50% of Mon3/2..Fri3/13, data date 3/9 → `P2 … progress_x in days after 3/2 5.5 today in days after 3/2 7.0`. note.
- F3 (P14) percent 150 → `P14 progress 150.0 progress_x 434.065 x1 434.065 done True`: Placed.progress unclamped vs oracle `(0,100]`. restore (`session_payload._values_of`) has no range check (READ).
- (12:4xZ) p_restore.py on proto: `restore same layout json: True` (HELD); tampered "150" → `tampered restore: accepted` / `tampered items [('1', 150.0, True), …]` (F3 confirmed via the record door).
- p_bytes.py on t vs proto: Z4 mixed excel→sched show-on 0%, Z4b sched→excel, Z5 extras selected all values empty, Z6 target 99 (refused 'unknown'), Z7 excel timeline, Z7b excel compare: IDENTICAL digests both trees (HELD). Proto mixed pair with percents: `slack runs ['', '', '', ''] legend [... 'done', 'progress', ...]` (as planned).
- (12:4xZ) p_law1b.py (proto): unflagged target 4 named with sentinel → `current drawn ['1', '2', '3'] target_name ''`, `legend ['DS: driving slack to Unique ID 4 (working days)']`, `TARGETNAME in layout json: False` (HELD).
- READ: left-off list uses `i.name`/`r.name` (`gone = [...]` both layouts) → extras never in left-off (HELD). pptx item descr uses `p.name` not label (HELD). pdf `name=` is a content-stream comment `% …` (`pdf._mark`) — not alt text.
- READ: `format_days` already turns -0.00 into 0.00; studio table writes `format_days(v).removesuffix(" d").replace("-", MINUS)` = same rounding/sign as `format_value_days` (HELD). `_slack_change` is computed from SHOWN values → was+change==now holds (HELD).
- READ: no ellipsis/truncation of labels anywhere (grep) → extras never cut (HELD).
- (12:4xZ) p_longname.py (proto) target name length N, show on: N=200 → `legend slack x 108.0 w 701.2 right 809.2`; N=255 → `right 858.7`; N=1000 → `legend slack x 108.0 w 1070.5 right 1178.5` (slide W=960, `onepager.py:W, H = 960.0, 540.0`). Holds to MS Project's 255; overflows past ~300.
- p_slack_cases.py (proto): NOTINPRIOR → `('4', 'new', 'DS 0.00 d (target)')`, others `DS v` (HELD as planned); TWODAYS → `DS 2.60 d` etc no was; `TWODAYS slide notes []` while `slack_day_note` exists for the tables ("…each side's slack is shown in its own days.") → the slide gives no day-length hint (note).
- p_sep.py (t): plan b.7 rule's hue:tone separation → `pairs 80 below 1.5:1 49 at/above 3:1 0`; worst `LOW lodestar:contrast hue 5 5BFF9E tone 94FFC0 sep 1.07`; LODESTAR default Dark all six < 1.5 (`lodestar:dark hue 2 FFCB5C tone FFDD95 sep 1.15`). Plan pins only text-ink contrast. GAP.
- (12:46Z, date -u) re-ran planner sched_same.py on t and proto: Z1/Z2/Z3 lines identical both trees (HELD). test_record_2_2 on proto: `22 passed in 3.17s` (HELD).

## DONE — returned D2T-01..06 (see return). Not reached: painters/renders (no browser), Compare window cases for F1 (Timeline only executed), deck-without-record face, 2.2.x/2.4.0 archives.
