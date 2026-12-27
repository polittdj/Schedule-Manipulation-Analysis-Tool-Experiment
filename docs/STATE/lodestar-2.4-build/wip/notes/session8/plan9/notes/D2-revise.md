# D2-revise notes (started)
- started; reading plan/briefs/attacks. No edits yet.
## 13:0xZ evidence re-run (own copies: S=$B/scratch/D2-revise/{t = git archive 254ea1f9, proto = cp of D2-plan/proto}; imports proven)
- D2T-01 CONFIRMED: `cd $S/proto; PYTHONPATH=$S/proto/src python -u $S/probes/p_timeline.py` → `P1 item 1 x0..x1 112.0 310.96 progress None progress_x None` / `P1 legend kinds [... 'done', 'progress', ...]`
- D2T-06 CONFIRMED (same run): `P2 ... progress_x in days after 3/2 5.5 today in days after 3/2 7.0`
- D2T-03 CONFIRMED: same run `P14 progress 150.0 progress_x 434.065 x1 434.065 done True`; p_restore.py → `restore same layout json: True`, `tampered restore: accepted`, `tampered items [('1', 150.0, True), ...]`
- D2T-02 CONFIRMED: `cd $S/t; ... p_sep.py` → `pairs 80 below 1.5:1 49 at/above 3:1 0`, `LOW lodestar:contrast hue 5 5BFF9E tone 94FFC0 sep 1.07`
- D2T-04 CONFIRMED: p_longname.py 1000 (proto) → `legend slack x 108.0 w 1070.5 right 1178.5`; with oracle (p_longname_r.py 1000) → `legend_pt 2.0 faults [Fault(kind='off_slide', where='legend:8', ...)]` (oracle DOES name it at 1000; W=960 `onepager.py:1515`)
- D2B-05 CONFIRMED: longname.py (proto) → `name 255: ... legend_pt 5.0 ... faults []`, `name 400: ... legend_pt 3.94...`; longname_r.py → `name 600 ... legend_pt 2.69`, `name 1000 (_chain fixture, 680 chars) ... legend_pt 2.39 ... faults []`. LEGEND_SIZES=(6.5,5.75,5.0) (`onepager.py:1668`); emergency shrink `max(2.0, …)` in legend_zone.
- D2T-05 CONFIRMED: p_slack_cases.py → `TWODAYS slide notes [] day note Driving slack change not computed: ...`. READ: layout notes go to the PAGE notice "Read with an assumption" (`lodestar_studio.py` `assumed = lay_notes + tuple(cdoc.notes)`), the slide face has no notes area; Excel "Notes" table already carries slack_day_note (`onepager_compare.py` Table("Notes"...)).
- D2B-01 CONFIRMED: clipbox.py → `span getBBox [10, 100] gBCR [18, 100]` = bar = unclipped.
- D2B-02 CONFIRMED: slack_alone.py (t) → `row 1 unchanged ... slack 1.00 -> 2.00` ... `row 4 slipped finish 2026-03-06 -> 2026-03-09`.
- D2B-03 CONFIRMED: unplaced.py → `unplaced on a painter that drew nothing: []`, `dom_scene problems: 24 ["in the model, never painted: ...`; READ SVG_TEXTS (`querySelectorAll('text')`, cls of <text>), `unplaced` `continue`s when got is None; dom_scene compares `t["text"] != box.text`.
- D2B-04 CONFIRMED: tone_round.py → `channels 240, disagreements 4` (dark h1 b 223, bright/print h3 b 249, apollo h7 g 171).
- D2B-06 CONFIRMED READ: lodestar_studio.css:439 `.lss.is-reveal .lss-glyph{animation:ls-grow…}`; lodestar_slide.js:298-301 `origin` on bar.
- D2B-07 CONFIRMED READ: pdf.py `_Page._mark` writes `% name`; `_Page.shape` has no W clip.
- D2B-08 CONFIRMED: proto `slack_legend` has `assert`; `bandit -q -r <proto onepager_compare.py>` exit 1, pristine exit 0.
## next: feasibility probe for D2T-02 (sep>=3 with ink AA), then rulings + rewrite
- D2T-02 feasibility (mine): `cd $S/t; PYTHONPATH=$S/t/src python -u $S/probes/r_feasible.py` → `rows 80 with a tone at sep>=3 AND inside ink>=4.5: 35` (a 3:1 separation floor is infeasible for 45/80 hues); `MARK ... min inside-ink vs hue|tone` 4.78 (polaris:daylight, export:print) .. 8.37 → a mark in the inside ink is >=4.78:1 against both sides.
- D2B-08 extra: proto `bandit -q -r .../onepager_compare.py` exit 1; pristine exit 0.
- READ: proto legend `done` uses `seq` (the kept rows of scene(k)); `progress` used `shown` with percent>0.
- READ: LEGEND_SIZES (6.5,5.75,5.0) `onepager.py:1668`; legend_zone emergency `max(2.0, ...)`.
## RULINGS (13:2xZ): accepted 13, in part 1 (D2T-05), refuted 0. Design changes: progress legend predicate = progress_x (D2T-01); done MARK (1-pt band in inside ink, when progress_x < x1) (D2T-02); Placed.progress=min(100,p) (D2T-03); long-name fallback to "Unique ID N" when the named entry exceeds one legend row at 5.0 pt + tests at 255/1000 (D2T-04/D2B-05); day note into Compare layout notes (D2T-05 part); O1 says approximate (D2T-06); D2p clip tests by attributes+pixel (D2B-01); slack-alone test on equal-date rows + mutant (D2B-02); no slack role, assert painted.problems==[] (D2B-03); integer half-up (13v+7pole+10)//20 + 4 named channels (D2B-04); span class lss-glyph + origin (D2B-06); counts via deck XML / `% Done:` + D2c clip primitive (D2B-07); no assert in src (D2B-08).
## next: edit plan in place, briefs, REVISION-D2.md, HOW TO RUN IT
## 12:58Z DONE edits: plan revised in place (marks [D2T-nn]/[D2B-nn]; (e) rows 13-18; (h) rewritten; HOW TO RUN IT appended); briefs _COMMON, D2a, D2b, D2t, D2c, D2p, D2e revised; REVISION-D2.md written. Shared-file check: 32 owned entries, no duplicate ($S/owned.txt).
## next: return
