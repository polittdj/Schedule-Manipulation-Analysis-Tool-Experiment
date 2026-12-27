# LEAD RULINGS — session A176 (the lead NOT on Fable), 2026-12-06 ~03:16Z, on PLAN-R sections 4 / 9 and R-attack

These OVERRIDE the briefs (`_COMMON-R.txt`, `D2a.md`, `P0.md`, `D2t.md`) wherever they differ. Every NUMBERS / LAW 1 line
still waits for a Fable check (stage E). Head of the branch: `cc165f5` (documents only past `1425f526`: the briefs' lines hold).

## L-1 — REVERSED. No SUMMARY is ever shaded, at any percent (CONTRACT ruling 24 "match how Microsoft project does it";
## RA-03: MS Project's Gantt Chart view draws no progress on a summary). NUMBERS.
The carrier is the DONE PART ITSELF — no "summary" word is added to the record (a third shape word is UNVERIFIED in the
released readers). Exactly:
1. `web/lodestar_schedule.py::_done_part(task)`:
   - `task.summary or task.milestone or task.percent is None or task.percent <= 0` → `None`;
   - `task.percent >= 100` → `1.0` (a complete task: the whole bar; S9-lead's L6 probe measured Stop == Finish on every 100 % task
     of the four real files);
   - else the fraction exactly as D2a item 2 writes it (Stop, the instants, 6 places, `<= 0` → None, `min(part, 1.0)`).
   Docstring and `OnePagerItem.done_part`'s docstring say so (set for a non-summary, non-milestone task with `0 < percent <= 100`;
   `None` for a summary at any percent and for every Excel list's item).
2. `reports/onepager.py::shade_part` gains a FOURTH parameter `schedule: bool`:
   ```
   def shade_part(milestone: bool, percent: float | None, done_part: float | None, schedule: bool) -> float | None:
       if milestone or percent is None or percent <= 0:
           return None
       if schedule:
           return done_part        # the file's word only: a summary carries none, at ANY percent (ruling 24)
       return 1.0 if percent >= 100 else None   # an Excel list's item: no Stop, no summaries; complete = the whole bar
   ```
   Callers pass `schedule=bool(item.shape)` (a schedule's item carries `shape` "task" / "milestone" —
   `lodestar_schedule.py` `shape=`; an Excel list's item keeps the default `""`). FIRST prove on HEAD (grep + a probe) that no
   Excel-list path sets a non-empty `shape`; if one does, STOP and report — do not invent another flag. Compare: CURRENT's bar
   uses CURRENT's item (`current_done_part`, `current_percent`, and CURRENT's shape).
3. THE RECORD: the 12th cell ("Done part") is written on EVERY row whose item carries a done part — now also each complete
   non-summary, non-milestone task (`repr(1.0)` → `"1.0"`). Refusals by name: the brief's list, with "no percent complete between
   0 and 100" re-worded for `0 < percent <= 100`, PLUS: a row at 100 % whose part is not exactly `1.0` → "no export writes".
   An ELEVEN-cell row (a 2.4.0 record) restores with no done part: its complete tasks draw NOTHING (what 2.4.0 drew) — pin it.
4. Z1/Z2/Z3 export digests: if any moves, prove (a diff of the record text before/after) that the ONLY change is the 12th cell on
   complete rows; then re-pin it BY NAME with a comment "L-1 (A176): complete tasks carry Done part 1.0", before/after digests in your
   RETURN. If anything else moves: STOP and report.
5. Tests change with it: the brief's line "SUMMARY → the whole bar too (L-1 …)" becomes "a complete SUMMARY → nothing shaded, live AND
   restored"; the census test's set = the TEST's own reader computation `not summary and not milestone and ((0 < % < 100 and a Stop
   parses) or % >= 100)` (print the counts; the 117 complete summary items of each SSI document carry none); the Compare test's
   complete summary has NO `progress_x`. The 99 % witnesses (24-h UIDs 302 / 385 → 1.0, 267 → 0.0 → nothing, 389 → 0.75; LTF2 6997
   → 0.091498; SSI 4593 / 6997 / 4136) are unchanged. Mutant to add: drop `task.summary` from the `>= 100` path → red by name.
6. The done MARK (the check on a complete item) is unchanged — HEAD's behaviour.

## The rest
- L-2 YES. L-4 YES (extended by L-1.3; PRIOR's rows carry it — LAW 1 for Fable). L-5 YES. L-6 YES (no "no Stop" sentence).
- L-3: build the default `PROGRESS_LEGEND = "Shaded: work done through the Stop date"`; the operator is being asked; the words
  change in one constant later.
- L-7, L-8, L-9, L-10, L-11, L-12: YES / keep, as defaulted. L-13: stage F.
- L-14: build THE TONE RULE as written (darker on 7 daylight hues), D2t pins the census; the operator is being asked (question 3).
- RA-01 (the witness test over the committed 24-h file and Large Test File 2) and RA-04 (`slack_legend` keeps the "target_name
  non-empty" clause) — YES, as the D2a brief already folds them.
- A175's scratch (`$B/scratch/R-merge/…`, `R-fold/…`, `L6-plan/…`, `R-judgeD/xml/`, `P-plan/x/`) is GONE (container replaced). Their
  printed lines are testimony: re-run what you rely on under `$B/scratch/<your id>/`.

## THE OPERATOR'S ANSWERS (question box, ~03:20Z 2026-12-06) — added after the builders started
- Q1 the key: "Through the Stop date (Recommended)" → `PROGRESS_LEGEND = "Shaded: work done through the Stop date"` (L-3 settled).
- Q2 more than one slide: "One at a time, arrows (Recommended)" → planP b.6's pager (stage Pb / Pj).
- Q3 POLARIS² daylight: "Darker shade (Recommended)" → THE TONE RULE as written (L-14 settled).
- Q4 (the screenshot), in the operator's own words: **"round it to whole days for now."** → L-15 below.

## L-15 — THE FINISHED PART IS ROUNDED TO WHOLE DAYS (the operator, above). NUMBERS (Fable, stage E). ONE function changes.
The lead's definition (UNVERIFIED against MS Project's own drawing — no screenshot): the shaded end snaps to the nearest whole
calendar day ON THE DRAWN BAR, keeping plan10 T-01's share-of-the-span (so a 1 % task is not "the Stop date"). In
`web/lodestar_schedule.py::_done_part`, for `0 < percent < 100` with a Stop (summaries / milestones / 100 % as in L-1):
```
num = int((stop - start).total_seconds())             # whole seconds: the stored instants carry none finer (prove it)
den = int((finish - start).total_seconds())           # > 0 (finish > start, checked above)
days = (finish.date() - start.date()).days            # the drawn bar's length in calendar days (= item.finish - item.start: prove it)
if num <= 0:
    return None
if days <= 0:                                         # a same-day bar (drawn 3 pt): whole or nothing
    return 1.0 if 2 * num >= den else None
k = (2 * num * days + den) // (2 * den)               # half-up, exact integer arithmetic — no float rounding at .5
if k <= 0:
    return None
return 1.0 if k >= days else round(k / days, 6)
```
`OnePagerItem.done_part`'s docstring says it is the share rounded to whole drawn days. Every witness value in the brief
(0.002597, 0.737582, 0.712773, 0.275048, 0.276462, 0.75, 0.091498) is SUPERSEDED: each test computes its EXPECTED value by hand from
the dates it prints (start, finish, Stop, the drawn days, k) — written in the test as literals with that arithmetic beside them,
never by calling the rule under test. The census counts move (a task rounding to k = 0 carries no done part): the test computes
its set with its own integer arithmetic and prints the counts. Mutants to add: float `round()` in place of the integer half-up
(must go red on a hand-built exact-half case), and `days` from the instants instead of the dates (red by name).

## ADDENDUM ~06:20Z — the second D2a verify (wf_c8449fa1-b16) refuted two premises of L-15. QC-3: what fell.
- FELL: L-15's "whole seconds: the stored instants carry none finer". The reader at cc165f5 ACCEPTS fractional seconds (the 11 golden
  files carry none: "fractions 0"), so `int(total_seconds())` truncates: a sub-second bar across midnight gives den = 0 ->
  ZeroDivisionError inside document() (lodestar_actions catches only ValueError/Refused), and a tie can flip (oracle 1.0, got 0.5).
- FELL: L-15 dropped the brief's "<= 0 -> None" after rounding: a bar of > ~2,000,000 days with k = 1 gives round(k/days, 6) = 0.0 ->
  a zero-width span, a "Shaded" legend entry, a record cell "0.0" that every door then refuses (the program refuses its own export).
- NEW (lens B F1): with the part at 6 places, `shade_shows`'s strict `part * days > cut` decides a done point lying EXACTLY on the
  window's first day by the 6th decimal (k=2 of 3: 2.000001 -> a 1.4e-5-pt span + legend; k=1 of 3: 0.999999 -> nothing).

## L-15a (amends L-15). NUMBERS. `_done_part`'s num / den in EXACT MICROSECONDS (timedelta's own resolution, no truncation):
    num = (stop - start) // dt.timedelta(microseconds=1)
    den = (finish - start) // dt.timedelta(microseconds=1)     # > 0 exactly when finish > start (checked above)
  the rest of L-15 unchanged, and the last line becomes:
    if k >= days: return 1.0
    part = round(k / days, 6)
    return part if part > 0 else None                          # a share that rounds to nothing at 6 places draws nothing
## L-16. NUMBERS. `onepager.shade_shows` decides a left-cut bar in WHOLE DAYS (L-15: a schedule's done point is day k of its bar):
    return int(part * (finish - start).days + 0.5) > (window[0] - start).days     # half up; part * days is k to within 5e-7 a day per day
  (every other line of shade_shows unchanged). A done point exactly on the window's first day shows NOTHING: no span, no legend.
  A part off the k/days grid (only a hand-made record: the reader checks no part against its dates, brief item 8) is decided at its
  nearest whole day — stated in the docstring. Bars over ~1,000,000 days: the rounding is not exact — UNVERIFIED, absurd, stated.
## Tests the fixer adds (each red on the pre-fix tree by name, green after; expected values by hand, arithmetic beside them):
  defect A (sub-second bar across midnight: no exception, value by hand), the fractional tie (".9 s past a non-integer tie": exact),
  defect B (k = 1 of 2,560,350 days: None, no legend, no 12th cell, the export restores at every door), L-16 (k = 2 of 3 and k = 1 of 3
  on the window's first day: no span, no legend; k = cut + 1: span and legend, Timeline AND Compare), and lens B's survivors MB, MC
  (a slide that drops a shaded item: no legend), MJ (one-day exact half -> 1.0), MU (zero-length non-milestone in progress with a Stop
  -> None), MK (a hand-built item holding an UNSELECTED key never reaches a label). Fix the docstring nit ("on HEAD it passes").
## Accepted, recorded for stage E (Fable): a FORGED record can shade a complete summary or carry an off-grid part (L-6: no summary
  word; brief item 8: no date check); the real files cannot tell the float-round / days-from-instants mutants (hand cases do);
  24 h UID 389 (67 %) is shaded whole (share exactly 1.5 of 2 days, half up).
