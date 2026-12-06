# RECHECK of the stage-D2 plan and its six briefs on H = `1807d003` (sub-agent `recheck`, session 9 / A175, 2026-12-05/06 UTC)

Model: NOT the lead's (Opus). Every line is TESTIMONY until the lead re-runs it.
Tree: `T=$B/scratch/recheck/t` = `git -C $M archive 1807d003 src tests tools pyproject.toml lodestar` (import proven:
`…/scratch/recheck/t/src/schedule_forensics/__init__.py`). For the group-5 comparison only: `P=$B/scratch/recheck/p` = the same
archive of `254ea1f9`. Every python ran as `cd <tree> && PYTHONPATH=$PWD/src:$PWD/tests[:$PWD/tests/reports] python -u …`; one pytest at
a time, `-q -p no:cacheprovider`. Probes (mine, re-created; the planner's and reviser's are gone): `$B/scratch/recheck/probes/`
`zprobe.py`, `lprobe.py`, `tones.py`, `twodays.py`, `restore150.py`, `stop.py`, `floor.py`, `unplaced.py`. Notes: `$B/notes/recheck.md`.

COUNTS: HOLDS 54 · CHANGED 6 (18, 22, 28, 41, 55, 68) · FALSE 7 (12, 15, 50, 52, 61, 62, 67) · NOT RUN 3 (29, 69, 70) — 70 lines.

| # | brief | the line (short) | command | printed | verdict |
|---|---|---|---|---|---|
| 1 | plan (a)1, D2a | `ADDED_2_5` does not exist | `grep -rn ADDED_2_5 src tests tools --include=*.py \| wc -l` | `0` | HOLDS |
| 2 | D2a 1 | `Placed`/`PlacedCompare` end at `finish_w`; `ADDED_2_4_ITEMS` 10 keys | lprobe.py | `Placed fields last 4 [… 'start_w', 'finish_w']`, same for PlacedCompare | HOLDS |
| 3 | D2a 2 | `CompareRow` has no `current_percent`; ends `prior_extras, current_extras` | lprobe.py | `CompareRow last 3 ['slack_change_days', 'prior_extras', 'current_extras']` | HOLDS |
| 4 | plan b.5 | `W, H = 960.0, 540.0` at `onepager.py:1515` | `grep -n "W, H = "` | `onepager.py:1515:W, H = 960.0, 540.0` | HOLDS |
| 5 | plan b.5, D2a 7 | `LEGEND_SIZES = (6.5, 5.75, 5.0)` at `:1668`; `legend_zone` floor `max(2.0, …)` | grep | `1668:LEGEND_SIZES … (6.5, 5.75, 5.0)`, `2783: pt = max(2.0, …)` | HOLDS |
| 6 | D2a 6 | `MONO_CHAR_W`; `LEGEND_X0 = LANE_COL_X1` | grep + python | `1562:MONO_CHAR_W = 0.6`; `LEGEND_X0 108.0`; Timeline `X1 944.0`, Compare `SUMMARY_X1 944.0` | HOLDS |
| 7 | plan (e)9, D2a 4 | `build_layout(` has two callers | `grep -rn "build_layout(" src` | `web/onepager.py:247`, `:256` (+ the def) | HOLDS |
| 8 | plan (a)4 | no painter clips | `grep -ci clip` ×5 | `0 0 0 0 0` | HOLDS |
| 9 | plan (e)8, D2a 5 | `format_days` ASCII, `format_signed_days` U+2212 and `+0.00 d` | python | `['12.00 d', '-3.50 d', '0.00 d'] ['−3.00 d', '+0.00 d', '+0.00 d'] 0x2212` | HOLDS |
| 10 | plan (a)13 | `_status(start_delta, finish_delta)` reads dates only | read `onepager_compare.py:440` | signature and body: dates only | HOLDS |
| 11 | D2a test, [D2B-02] | `_chain(3)` vs `_chain(3, target_day=9)`: rows 1–3 unchanged, row 4 slipped | lprobe.py | `row 1 unchanged … 1.00 -> 2.00`, `row 2 … 1.00 -> 2.00`, `row 3 … 0.00 -> 1.00`, `row 4 slipped finish 2026-03-06 -> 2026-03-09` | HOLDS |
| 12 | plan (a)13 | "a test is owed (D2a)" for slack-alone | `grep -c "def test_a_change_of_slack_alone_is_not_a_change_log_entry"` in P and T | `1` (both trees) — it asserts rows 1–3 `UNCHANGED`, no change-log entry, "Seen red under a mutant" | FALSE (D2a's new test duplicates an existing pin; keep only its `_status` mutant or drop it) |
| 13 | plan b.2 | the reader clamps 33.3 / 150 / −5 | lprobe.py | `PERCENTS [('1', 33.3), ('2', 100.0), ('3', 0.0), ('4', 0.0)]` | HOLDS |
| 14 | plan b.2, L5 | the restore accepts a percent of "150" | restore150.py (`schedule_from_record`) | `tampered 150 accepted`, `-5 accepted`, `1e3 accepted [('1', 1000.0) …]`, `nan refused PayloadError … a percent complete that is not a number` | HOLDS (and wider: −5 and 1e3 too — L5's check must refuse all three) |
| 15 | D2a test | "live vs `list_from_record` of the record" | read `session_payload.py:443/466` | `list_from_record` reads an Excel list; a schedule comes back by `schedule_from_record` (format 4) | FALSE as named (use `schedule_from_record` / `restore_payload`) |
| 16 | D2a 9, [D2T-05] | two day lengths: slide notes empty; `slack_day_note` non-empty | lprobe.py, twodays.py | `TWODAYS slide notes []`; `Driving slack change not computed: … 480 minutes … 600 minutes …`; `cdoc.notes ()` | HOLDS |
| 17 | D2a 9 | page shows layout notes: `assumed = lay_notes + tuple(cdoc.notes)` | grep | `lodestar_studio.py:567` | HOLDS |
| 18 | D2a 9 | the slide's missing "was" is said nowhere on the page | read `_slack_section` (group 5, ZF-01) | `elif can_show and not same_day:` → "The change is not computed: PRIOR counts … day and CURRENT … day. Hide it, or load …" (change on) / "The change is not shown: …" (off) | CHANGED: group 5 now says it on the page in every switch state; item 9 would add a SECOND sentence of the same fact under "Read with an assumption" |
| 19 | plan b.2 [D2T-06] | 3/2–3/13 at 26.8387 pt/day | lprobe.py | `P2 x0..x1 138.8387 434.0645 … pt/day 26.8387` | HOLDS |
| 20 | plan b.5, Q3 | `done` shows below 100 % | lprobe.py | `legend kinds timeline [… ('done', 'Complete') …]` with items at 50 % / 0 % | HOLDS |
| 21 | plan b.5 / D2a 7 [D2T-04] | 1000-char entry → `legend_pt 2.0` | lprobe.py (`legend_zone` direct) | `LEGEND name 1000 pt 2.0000` | HOLDS |
| 22 | D2a test `[200\|255\|1000]` | the 200 and 255 entries carry the name | python: longest name that fits one row at 5.0 pt, Compare `x_right 944` | `'N' 203`, `'a' 264`, `'Activity ' 370`, `'W' 155` | CHANGED: glyph-dependent — a 255-char name of capitals reads "Unique ID N"; the test must fix its alphabet (lowercase ≤ 264) or assert the RULE, not "carries the name" |
| 23 | plan (e)2, (f) | Excel list tripwire | `pytest tests/reports/test_record_2_2.py` | `22 passed in 2.54s` | HOLDS |
| 24 | plan (e)4, D2a 8 | pins to move exist by name | grep the five names + `_ADDED_ITEM_FIELDS`, `strip_added`'s `drop = set(op.ADDED_2_4)` (`:1534`), the worker's `getattr(op, "ADDED_2_4", ())` (`:1742`), JSON length (`:884`) | all found | HOLDS |
| 25 | plan (e)4 | `test_onepager_date_runs.py` today | pytest | `92 passed, 1 skipped in 111.65s` (= the proto's 93) | HOLDS |
| 26 | plan (e)4 | `test_onepager_window.py` today | pytest | `15 passed in 0.30s` | HOLDS |
| 27 | plan b.6 | `format_days` ASCII pin's name | pytest `test_schedule_slack.py::test_days_are_the_products_minutes_to_days_and_format_days_writes_them_one_way` + the slack-alone pin | `2 passed in 1.78s` | HOLDS |
| 28 | D2a Z1/Z2/Z3 | "drawn as 254ea1f9 drew it" digests | NOT re-runnable (`sched_same.py` gone); zprobe.py, my fixture, on P and on T | bare `build_layout`: equal on both; via `subtitle_for` with ONE lane: `254ea1f9 layout c5fe74cb… ('1 swimlanes')` → `H 8bc7b89c… ('1 swimlane')` (pptx/pdf too); two lanes and Compare: equal | CHANGED-RISK: group 5 moves a schedule slide's subtitle whenever a count is 1 — re-make the digests ON H (name the test after `1807d003`), never copy the plan's constants |
| 29 | plan b.2 numbers | proto lines `667.87`, `C item 1 … 587.67`, `P14 progress 150.0` | — | prototype gone; `666.67 + 0.4 × 3 = 667.87` checks by arithmetic | NOT RUN (prototype gone) |
| 30 | D2b | `SVG_TEXTS` reads `<text>` and its own class | read `page_space_painters.py:91-105` | `[...svg.querySelectorAll('text')]`, `cls: t.getAttribute('class')` | HOLDS |
| 31 | D2b 3 [D2B-03] | `unplaced` silent on a painter that drew nothing; `dom_scene` names it | unplaced.py (`dom_scene(L, [], LODESTAR_ROLES)`) | `dom_scene problems …: 16 ["in the model, never painted: ('caption', 0) 'DATA DATE 3/1/26'"]`, `unplaced …: []` | HOLDS (16 here, 24 in the plan: another fixture) |
| 32 | D2b | `dom_scene` compares strings | read `:248` | `if t["text"] != box.text:` | HOLDS |
| 33 | D2b 1a | the oracle's label run = delta (risk: impact or delta) | read `page_space_oracle.py:719` | `extra = str((_get(p, "impact") or _get(p, "delta") if risk else _get(p, "delta")) or "")` | HOLDS |
| 34 | D2b 2 | `FAULT_KINDS` holds `off_slide`, none of the five new kinds | python | `FAULT_KINDS 38 ['off_slide', 'shape_off_slide']` | HOLDS |
| 35 | D2b 4 | 648 cases, no `schedule_cases` | python | `timeline 324 compare 324 total 648 schedule_cases False` | HOLDS |
| 36 | D2b gate | `test_onepager_page_space.py` once, timed | pytest | `111 passed in 59.13s` (wall 60 s) | HOLDS (current line) |
| 37 | D2b, D2a | builders `_task _mspdi _doc _pair _chain APART`; `STAGE`/`PHASE` | grep `test_onepager_schedule_tables.py` | all defined; `STAGE`, `PHASE` are field KEYS (`ext:…`, `:127`), `T.TEN` `:136` | HOLDS |
| 38 | D2t | WCAG helper names (`_all_views`, `ratio`, `_luminance`, `PROGRAMS`, `candidates`, `verdicts`) | grep | all at `:212`, `:153`, `:134`, `:164`, `:178`, `:186`; `test_onepager_bar_ink.py` `12 passed in 0.20s` | HOLDS |
| 39 | common, D2t [D2B-04] | four `.5` ties, integer half-up | tones.py (`(13*h+7*p+10)//20` vs `round`) | `channels 240 disagreements 4`: `lodestar:dark hue 1 ch2 … 222/223`, `lodestar:bright hue 3 … 248/249`, `lodestar:print hue 3 … 248/249`, `polaris:apollo hue 7 ch1 … 170/171` | HOLDS |
| 40 | plan b.3/b.7 | separation hue:tone | tones.py | `sep min 1.067 lodestar:contrast 5 5BFF9E 94FFC0 max 1.841 … below 1.5: 49 at/above 3: 0` | HOLDS |
| 41 | plan b.7 | dark views `1.07..1.45`, light + print `1.46..1.84` | tones.py | dark max `1.46` (`lodestar:dark 1.15..1.46`); light/print `1.46..1.84` | CHANGED (0.01: the half-up tones; no consequence) |
| 42 | plan (a)3, (e)6 | option C inside-ink:tone min 6.56 (polaris:jarvis) | tones.py | `overall 6.57` (`polaris:jarvis`) | HOLDS (+0.01 from half-up) |
| 43 | plan (a)3, b.7 | D6-literal fails: bright 2.83, daylight 2.93, print 2.99/3.00; `C55A11 3.00, B8860B 3.73, 1F8A8A 3.16` | tones.py | `bright 2.82`, `daylight 2.94`, `export 3.0`; `C55A11 3.0, B8860B 3.73, 1F8A8A 3.17` | HOLDS (±0.01; the refutation stands) |
| 44 | plan b.3, D2t, D2c | MARK min 4.78 | tones.py | `MARK … polaris:daylight 4.78 … export:print 4.78 … overall 4.78` | HOLDS |
| 45 | plan b.3 [D2T-02] | 35 of 80 can reach sep ≥ 3 with inside ink ≥ 4.5 | tones.py (any colour, luminance search) | `feasible … 35 of 80` | HOLDS |
| 46 | D2c 1 | `LANE_TONE` = `1E3C64 D99464 26512C 502967 D1B060 6DB3B3 682133 37461F 30486B 5B472E` | tones.py (half-up, pole by `contrast_ink`) | identical ten | HOLDS |
| 47 | plan (e)7 | neutral ink on the ground | tones.py + `--panel` over `--bg` | lodestar `5.62..12.85`; polaris `5.95/5.52/5.0/5.4` (jarvis's rgba panel over `--bg`); `_MUTED` on white `5.83` | HOLDS |
| 48 | plan b.5, D2c 4 | unknown kind → lane chip `8C6D46` | python | `LANE_PALETTE[-1 % 10] 8C6D46`; pdf `_legend_glyph` `else: hue = LANE_PALETTE[color % …]` | HOLDS |
| 49 | D2c | `_Page._mark` writes `% name`; `_Page.shape` has no clip | read `pdf.py:303`, `:383-400`; `grep -c clip` 0 | as stated | HOLDS |
| 50 | plan b.3 item 4 | `s.freeform(points, fill=…, closed=True, line=None, name=…)` | read `pptx.py:677` | `line` and `line_pt` are REQUIRED keywords | FALSE as written (TypeError without `line_pt`); D2c's brief passes `line_pt=0` — the brief HOLDS |
| 51 | D2c anchors | `LANE_PALETTE _INK _MUTED contrast_ink inside_ink _Slide.shape _label _dates _item_descr _ROUND_F _legend_glyph` | grep | all found; `_ROUND_F = 0.16667` (`pdf.py:129`); pdf imports `LANE_PALETTE` from pptx (`:87`) | HOLDS |
| 52 | D2c must-hold | `tests/reports/test_pptx_export*.py` | `find tests -name "test_pptx*"` | `test_pptx_roundtrip.py`, `test_pptx_libreoffice_interop.py` only | FALSE (the glob names nothing; use those two) |
| 53 | D2c must-hold | painters file today | pytest `test_onepager_painters.py` | `100 passed in 134.68s` | HOLDS (current line) |
| 54 | D2c/D2p must-hold names | `test_both_exporters_paint_each_date_run_in_the_cell_the_layout_reserved`, `test_a_name_inside_its_bar_is_set_in_the_bars_inside_ink`, `_blocks`, `_run_problems`, `_short_print_hues`, `test_every_text_inside_a_bar_is_set_in_its_bars_contrast_ink`, `test_every_text_reaches_wcag_aa_in_every_view`, `_sweep`; files date_run_rules, legend_caption, deck_fallback_schedule, painters_render, frame_browser, schedule_words, studio_api, pyz, py310 | grep / `[ -f ]` | all present | HOLDS |
| 55 | D2p, plan b.3 [D2B-06] | reveal rule at `lodestar_studio.css:439` | grep | now `:441` (`.lss.is-reveal .lss-glyph{animation:ls-grow .55s …}`) | CHANGED (group 5 added two lines above) |
| 56 | D2p | `lodestar_slide.js:298` bar `origin` string | grep | `298: var origin = "transform-origin:" + p.x0 + "px " + p.y + "px;--d:" …` | HOLDS |
| 57 | D2p | `PAL[0] = 3`; `laneInk` = `--viz-H-contrast`; Polaris² `--lane-K-ink`; `laneVar` in both js; `.lss-delta` mono 600; `.lss-label.is-in` `var(--bar-ink,…)`; `print-color-adjust:exact` | grep | `var PAL = [3, 1, 2, 5, 4, 6]`, `:62`, `sf-themes.css:32/48`, laneVar 4/5, css `:393/:394/:495` | HOLDS |
| 58 | D2t 4 | no `color-mix` in either sheet | `grep -c color-mix` | `0`, `0` | HOLDS |
| 59 | plan b.9 | the tour has 7 steps | python `len(lodestar_studio.TOUR)` | `TOUR 7` | HOLDS |
| 60 | plan b.9 | `/api/state` gains no key (fields ride in `layout`) | read `server.py:915`, `studio_state` | keys `page … "layout": _layout_blob(model) …` | HOLDS (read; no key list pinned here) |
| 61 | plan (a)16, D2e 1 | `_SLACK_WHERE` ends "…does not draw driving slack yet."; NO test pins it | grep | text at `lodestar_studio.py:2100-2103`; but `tests/lodestar/test_lodestar_schedule_card.py:61` pins its FIRST sentence (`assert SLACK_WHERE in _section(live)`, `:651`) — in `254ea1f9` too | FALSE (D2e must keep the first sentence word for word) |
| 62 | D2e 1 | "If `SCHEDULE_HELP` says nothing of shading, add ONE clause" | grep tests | `test_lodestar_schedule_card.py:330` `== HELP` (equality, in `254ea1f9` too); `test_lodestar_schedule_words.py:1805` (substrings) | FALSE as a free edit: the clause turns a file D2e does not own red → D2e must own `test_lodestar_schedule_card.py` or leave `SCHEDULE_HELP` alone |
| 63 | plan (c), D2a | D2a after F; F's edits in `onepager.py` | `git diff 254ea1f9 1807d003 -- src` | `size_notes` (`counted()`), `subtitle_for` (singulars for a schedule); `lodestar_studio.py` (NO_SCRIPT_SLIDE, `data-ls-jsonly`, "needs a schedule in both slots", ZF-01 day line); `lodestar_studio.css` (+3/−2) | HOLDS (F is in; see rows 18, 28, 55) |
| 64 | plan b.9, gate | archive members | `build_lodestar.static_assets()`; zip namelist | statics: `lodestar_slide.js`, `lodestar_studio.css`, `lodestar_tokens.css` (not `onepager*.js`, `sf-themes.css`, `app.css`); members: onepager, onepager_compare, schedule_slack, web/onepager, pptx, pdf, lodestar_studio, **session_payload** | HOLDS (session_payload is a member: D2a now REBUILD NEEDED for it too) |
| 65 | gate | Python 3.10 at the named path | `--version`; import of owned modules | `Python 3.10.20`; `3.10 imports ok True` | HOLDS |
| 66 | L6 ruling | Stop is held and reduces like Finish | stop.py; read `schedule_read.py:1249-1250`, `lodestar_schedule.py:785` | `value std:Stop '2026-03-06T17:00:00'`, field `std:Stop` exists; Finish = `_parse_datetime(text).date()` | HOLDS |
| 67 | L6 ruling | "Stop == Finish draws the whole bar exactly" | floor.py | `uid 2 start 2026-03-05 finish 2026-03-05 x0 219.355 x1 222.355 width 3.0` — x of the finish date IS `x0` | FALSE for every bar on the 3-pt floor: Stop at the finish gives `px == x0` → "None" → a 100 % one-day task draws no span (the percent rule gave `x1`). Needs a mapping onto `[a, b]` (e.g. `stop >= finish → b`) |
| 68 | L6 / L5 ruling | "the record must carry each item's Stop" | read `session_payload.py:94-95,694-698`, `onepager_actions.py:788`, `OnePagerItem` fields | `VALUES_WIDTH = 11`, refusal "wider than eleven cells"; `onepager_actions` writes values rows from a deck's `percent`/`shape` facts; `OnePagerItem` has no stop | CHANGED scope: a 12th cell (or a new key) is a record FORMAT change (`SCHEDULE_FORMAT = 4`); also touches `web/lodestar_schedule.py` and `web/onepager_actions.py` (owned by NO brief) and the deck facts in `pptx.py` (D2c) for the deck-fallback restore |
| 69 | D2p, D2e, plan (d) | Chromium reports a clipped element's unclipped box; pixel pairs; renders | — | no browser in this task | NOT RUN (needs a browser) |
| 70 | plan (e)11 / (g) | Compare with risks, the released archives, `_sweep`'s background | — | — | NOT RUN (out of this task; carried UNVERIFIED) |

NOT RUN also: the lead's L6 MPXJ probe (`$B/l6/stop_probe.py`, Java) — not re-run here; the reviser's `clipbox.py` (row 69).

## Group 5 (`ab48e3ec`): does it move what each brief pins?
- **D2a** — YES. `subtitle_for` now writes singulars for a schedule ("1 swimlane", "1 item", "1 milestone", "1 activity"): any Z digest whose
  subtitle comes from `subtitle_for` with a count of 1 moves (row 28); the plan's Z1/Z2/Z3 constants are `254ea1f9`'s and must be
  re-made on H. `size_notes` changed words only for left-off/dense slides (not a Z case; `test_onepager_date_runs.py` and
  `test_onepager_window.py` unmoved: rows 25-26). Its item 9 now duplicates group 5's ZF-01 page line (row 18).
- **D2b** — NO (no file of it touched; 648 cases + 111 tests green, row 36). The oracle judges no subtitle or note words.
- **D2t** — NO (`lodestar_tokens.css`, `sf-themes.css` untouched; tone rows 39-47 recomputed on H).
- **D2c** — NO (pptx/pdf untouched; a schedule slide's subtitle string differs, but D2c's tests build layouts directly).
- **D2p** — LINE NUMBERS only: `lodestar_studio.css` +2 lines (reveal rule `:439` → `:441`) and a print rule for `.ls-noscript-slide`.
- **D2e** — YES in its file, NO in its target sentence: `_SLACK_WHERE` unchanged; the two-day line and "needs a schedule in both
  slots" changed around it; its pins (rows 61-62) existed already in `254ea1f9`.

## What changes a brief's build
1. D2a: re-make Z1/Z2/Z3 on H; drop or re-aim item 9 (row 18); the restore test uses `schedule_from_record` (row 15); the slack-alone
   test duplicates an existing pin (row 12); the long-name test's alphabet decides 255 (row 22); L5's range check must refuse −5 and
   1e3 as well as 150 (row 14); L6 needs a floor-aware Stop mapping (row 67) and a record-format change with files no brief owns
   (row 68) — and the fixtures need a `<Stop>` the read-only `_task` cannot write (inject into its XML).
2. D2c: must-hold glob → `test_pptx_roundtrip.py`, `test_pptx_libreoffice_interop.py` (row 52); under L6, the deck's facts carry Stop
   or a deck-fallback restore draws no span.
3. D2e: keep `_SLACK_WHERE`'s first sentence verbatim; `SCHEDULE_HELP` is pinned by equality in an unowned test (rows 61-62).
4. D2b: under L6 the `progress_x` rule recomputes from a Stop the layout must expose (a field beside `progress`, or the oracle cannot
   recompute it) — a fourth `ADDED_2_5_ITEMS` name the common block does not list.
